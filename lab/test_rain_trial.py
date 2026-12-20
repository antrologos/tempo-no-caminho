"""Vazamento, cobertura e inferência da comparação registrada."""
import json
from datetime import timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from . import rain_trial as t, test_wn_direct
from .collect import HOUR as H


def row(i=0, **changes):
    return dict(dict(site=str(i), end=t.START+(i+1)*H, batch="one", region="Norte",
                     network="INMET", release="demo", lead=3, window=(0,1), mm=.2,
                     gfs=.33, wn3=.45, path=.3, point=.3, combined=.46), **changes)


class RainTrial(TestCase):
    def test_clocks_and_freeze(self):
        self.assertEqual(t.s.iso(t.END), "2027-03-15T00:00:00Z")
        self.assertEqual(t.s.iso(t.CLOSE), "2027-03-22T00:00:00Z")
        with patch.object(t,"batches", side_effect=AssertionError):
            self.assertEqual(t.confirm(None,t.START-H)["status"],"waiting")
            self.assertEqual(t.confirm(None,t.CLOSE-H/60)["status"],"collecting")
        with patch.dict(t.LOCKS,{t.s.STATIONS:"wrong"}):
            self.assertRaises(ValueError,t.frozen)

    def test_no_data_does_not_pass(self):
        with TemporaryDirectory() as folder:
            result=t.report(Path(folder),t.CLOSE+H)
            c=result["confirmation"]
            self.assertEqual(c["primary"]["result"],"insufficient_evidence")
            self.assertEqual(c["without_attempt"],181440)
            self.assertIsNone(c["primary"]["total"]["scores"]["combined"]["brier"])
            self.assertFalse(c["publish_allowed"])
            self.assertIn("sem comprovação",t.markdown(json.loads(json.dumps(result))))

    def test_archive_closes_with_last_admissible_forecast(self):
        fx = test_wn_direct.ArchiveTests()
        fx.setUp()
        self.addCleanup(fx.doCleanups)
        fx.snapshot(.3)
        fx.snapshot(.9, ahead=2)
        with patch.object(t,"START",fx.decision):
            c=t.confirm(fx.block.fx.data,t.CLOSE)
            self.assertEqual(c,t.confirm(fx.block.fx.data,t.CLOSE+100*H))
        self.assertEqual(c["confirmed"],10)
        self.assertEqual(c["primary"]["total"]["n"],1)
        self.assertEqual(c["primary"]["total"]["different_native_labels"],1)
        self.assertAlmostEqual(c["primary"]["total"]["scores"]["point"]["brier"],.09)
        self.assertEqual(c["primary"]["total"]["scores"]["point"]["false"],1)
        self.assertEqual(c["snapshots_missing"],59)  # seis tentativas de dez pontos
        self.assertEqual(c["confirmed_without_snapshot"],9)
        self.assertEqual(c["unsigned"],50)
        self.assertEqual(c["receipt_blocks"]["verified"],1)
        self.assertEqual(c["near"]["n"],0)

    def test_preserve_and_validate_close(self):
        with TemporaryDirectory() as folder:
            root=Path(folder)
            path=root/"closed.json"
            t.confirm(root,t.START,path)
            self.assertFalse(path.exists())
            original=t.confirm(root,t.CLOSE,path)
            with patch.object(t,"batches",side_effect=AssertionError):
                self.assertEqual(original,t.confirm(root,t.CLOSE+H,path))
                path.write_bytes(path.read_bytes().replace(b"181440",b"181441"))
                self.assertRaises(ValueError,t.confirm,root,t.CLOSE,path)

    def test_history_can_arrive_during_grace_period_but_cannot_add_hours(self):
        fx = test_wn_direct.ArchiveTests()
        fx.setUp()
        self.addCleanup(fx.doCleanups)
        fx.snapshot(.3)
        with patch.object(t,"START",fx.decision),patch.object(t,"END",fx.decision+4*H):
            c=t.confirm(fx.block.fx.data,t.CLOSE)
        self.assertEqual(c["receipt_blocks"]["attempts"],3)
        self.assertEqual(c["unsigned"],20)
        self.assertEqual(c["primary"]["total"]["n"],1)

    def test_first_two_hours_and_missing_data(self):
        rows=[row(i,lead=lead,window=None) for i,lead in enumerate([.1,2,2.01,6.1,0])]
        rows.extend([row(5),row(6),row(7,point=None),row(8)])
        keys=[(r["site"],r["end"]) for r in rows]
        confirmed={k:((0,0,1,3,4),1) for k in keys[:-1]}
        obs={k:.2 for k in keys}
        del obs[keys[6]]
        out=t.adjudicate(rows,obs,confirmed,t.frozen())
        self.assertEqual((out["near"]["n"],out["primary"]["total"]["n"]),(2,1))
        self.assertEqual(out["after_snapshot_exclusions"],dict(missing_window=1,no_gauge=1,
                         outside_lead=2,missing_app=1,no_confirmation=1))
        self.assertEqual(out["outside_events"],5)
        self.assertRaises(ValueError,t.adjudicate,rows+rows,obs,confirmed,t.frozen())

    def test_count_alerts_before_consulting_rain(self):
        frames=[row(i,end=t.START+6*H,window=(i*2,i*2),path=.31 if i==0 else .2) for i in range(3)]
        outcomes={(r["site"],r["end"]):.2 for r in frames[:2]}
        result=t.diagnose(frames,outcomes,t.frozen())["path"]
        self.assertEqual((result["issued"],result["n"],result["alerts_before_gauges"]),(3,2,1))
        self.assertEqual(result["ranked"]["gfs"]["hits"],0)  # aviso no local sem medição
        self.assertEqual(result["scores"]["path"]["hits"],1)

    def test_control_is_paired_with_all_networks_per_time_block(self):
        rows=[]
        for day in range(t.DAYS):
            end=t.START+timedelta(days=day,hours=4)
            rows.extend([row(0,end=end,mm=0.,combined=0),row(1,end=end,mm=6,path=0)])
            if day%4:
                rows.append(row(2,end=end,mm=0.,combined=0))
        bands=t.intervals(rows,3)
        self.assertEqual(bands,t.intervals(rows[::-1],3))
        self.assertAlmostEqual(bands["path_misses"]["per1000"],-84000/len(rows))
        self.assertAlmostEqual(bands["path_false"]["per1000"],-147000/len(rows))
        self.assertEqual(bands["wn3_misses"]["per1000"],0.)
        self.assertIn("uncertain_or_worse_7",t.verdict(rows)["failures"])
        self.assertRaises(ValueError,t.intervals,[row(end=t.END+H)],3)

    def test_full_gate_and_extreme_safety(self):
        # 84 dias × 90 estações × 10 horários. Ganhos diferentes por dia.
        rows=[]
        for day in range(84):
            end=t.START+timedelta(days=day,hours=4)
            for h in range(10):
                for i in range(90):
                    wet=i%2
                    p=(1.-wet) if i<=day else float(wet)
                    rows.append(row(i,end=end+h*H,mm=6*wet,region=list(t.wn_shadow.REGIONS)[i%5],
                                    path=p,point=p,wn3=p,combined=float(wet)))
        self.assertEqual(t.verdict(rows)["result"],"review_for_replication")
        for r in rows:
            if r["mm"] == 6:
                r["combined"]=0
        self.assertIn("heavy_path",t.verdict(rows)["failures"])

    def test_no_missing_values_or_bogus_probabilities(self):
        self.assertRaises(ValueError,t.score,[row(mm=None)],"combined")
        self.assertRaises(ValueError,t.score,[row(path=1.1)],"path")
        self.assertEqual(t.score([row(mm=6,combined=.459)],"combined")["missed_ge6"],1)
        self.assertEqual(t.score([row(mm=.2)],"combined")["hits"],1)
