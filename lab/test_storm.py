"""Regras de tempestades, ablações, cronologia e concorrência na mesma hora."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from . import collect, operational as op, sources as s, storm as st, storm_model as model
from .science.archive import CORE, utc

H = collect.HOUR
START = utc("2026-12-21T12:00:00Z")
NOW = START-H/2
END = START+H
POINT = "IN81609"


def weather(code=81):
    return dict(temperature_c=22, dew_point_c=20, cape_jkg=1000, weather_code=code, precipitation_mm=.4)


def raw():
    return {k: weather(code) for k, code in zip(CORE, (81, 95, 0, 65))}


def image(flashes=1, motion=2, persistence=.2, status="ok"):
    return dict(flashes=flashes, goes=dict(motion={"60": motion},
                persistence={"60": persistence}, status={"60": status}))


class StormModel(TestCase):
    def test_agreement_not_raw_volume_or_duplicate_family(self):
        fields = raw()
        pred = model.predict(fields, 0, 0)
        self.assertEqual(pred["support"]["storm"], 2)
        self.assertTrue(pred["signals"]["storm"])
        self.assertFalse(pred["signals"]["volume"])
        fields["best_match"] = weather()
        fields[CORE[0]]["cape_jkg"] = 999
        self.assertFalse(model.predict(fields, 0, 0)["signals"]["storm"])
        fields[CORE[0]]["precipitation_mm"] = 6
        p = model.predict(fields, .3, .3)
        self.assertTrue(all(p["signals"].values()))

    def test_remove_one_requirement_at_a_time(self):
        for key, value, variant in (("dew_point_c", 12, "without_moisture"),
                                    ("cape_jkg", 0, "without_cape"),
                                    ("weather_code", 63, "without_showers")):
            fields = raw()
            fields[CORE[0]][key] = value
            flags = model.predict(fields, 0, 0)["signals"]
            self.assertFalse(flags["storm"])
            self.assertTrue(flags[variant])

    def test_invalid_inputs_are_not_dry(self):
        for key, value in (("cape_jkg", -1), ("dew_point_c", 24), ("weather_code", 94),
                           ("temperature_c", None), ("weather_code", False), ("cape_jkg", float("nan"))):
            fields = raw()
            fields[CORE[0]][key] = value
            self.assertIsNone(model.predict(fields, 0, 0)["signals"]["storm"])
        self.assertIsNone(model.predict(raw(), None, 0)["signals"]["storm"])
        self.assertIsNone(model.predict({}, 0, 0)["signals"]["storm"])

    def test_motion_requires_support_and_validated_satellite_sources(self):
        fields = raw()
        fields[CORE[0]] = weather(51)
        pred = model.predict(fields, 0, 0)
        self.assertFalse(model.joint(pred, image())["storm"])
        self.assertTrue(model.joint(pred, image())["joint"])
        self.assertFalse(model.joint(pred, image(0))["joint"])
        self.assertTrue(model.joint(pred, image(0))["without_glm"])
        self.assertFalse(model.joint(pred, image(persistence=2))["joint"])
        self.assertTrue(model.joint(pred, image(persistence=2))["without_goes"])
        for incomplete in ({}, image(None), image(True), image(status="weak_signal"),
                           image(motion=None), image(persistence=None)):
            self.assertIsNone(model.joint(pred, incomplete))
        fields[CORE[1]] = weather(51)
        self.assertFalse(model.joint(model.predict(fields, 0, 0), image())["joint"])

    def test_scores_do_not_reward_missing_cases(self):
        values = [(dict(app=False, storm=None), 1), (dict(app=False, storm=True), 1),
                  (dict(app=True, storm=True), None), (dict(app=False, storm=True), 0)]
        score = st.comparison(values, ("app", "storm"))
        self.assertEqual([v["n"] for v in score.values()], [2, 2])
        self.assertEqual((score["storm"]["hits"], score["app"]["misses"]), (1, 1))
        self.assertEqual(score["storm"]["far"], .5)
        self.assertIsNone(score["app"]["far"])


class StormFlow(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.data, self.folder = self.root/"data", self.root/"storm"

    def source(self, first=START, *, decision=NOW-H, missing=False, delay=H/8):
        rows = []
        fields = raw()
        if missing:
            fields[CORE[0]].pop("cape_jkg")
        for model_id in op.ENSEMBLES:
            fields[model_id] = {"members_mm": [.1]*op.MEMBERS[model_id[9:]][1]}
        for end in (first+H, first+2*H):
            for k, values in fields.items():
                rows.append(dict(point_id=POINT, source="open-meteo", model=k, kind="forecast",
                                 interval_start=s.iso(end-H), valid_at=s.iso(end), duration_minutes=60,
                                 retrieved_at=s.iso(decision), quality="ok", values=values))
        path = self.data/decision.strftime("forecasts-%Y%m%d%H%M.json")
        info = collect.save(path, "forecasts", rows, [], [], decision, panel=s.STATIONS)
        batch = decision, path.with_suffix(".jsonl.gz"), info
        op.snapshot(batch, self.root/"benchmarks", s.STATIONS.name, st.sh.SITES,
                    dict(engine="fixed", release="test"), lambda: decision+delay, st.Counter())

    def observe(self, end, mm, quality="ok"):
        when = end+H/10
        row = dict(point_id=POINT, source="INMET", model="automatic", kind="observation",
                   interval_start=s.iso(end-H), valid_at=s.iso(end), duration_minutes=60,
                   station_id="81609", distance_km=0, elevation_delta_m=0, quality=quality,
                   retrieved_at=s.iso(when), values=dict(precipitation_mm=mm))
        collect.save(self.data/when.strftime("inmet-%Y%m%d%H.json"), "inmet",
                     [row], [], [], when, panel=s.STATIONS)

    def issue(self, now=NOW, closed=None):
        return st.issue(self.data, self.folder, now, lambda: closed or now)

    def report(self, now=END+2*H):
        return st.report(self.data, self.folder, now)

    def test_forward_issuance_is_idempotent_and_independent_of_observations(self):
        self.source()
        self.observe(END, 6)
        self.observe(END+H, 0)
        self.assertEqual(self.issue(), "issued")
        self.assertEqual(self.issue(), "already_issued")
        self.assertEqual(self.report(END)["pending"], 2)
        later = self.report()
        self.assertFalse(later["publish_allowed"])
        self.assertEqual(later["replay"]["primary"]["storm"]["n"], 0)
        r = later["prospective"]
        self.assertEqual(r["primary"]["storm"]["n"], 2)
        self.assertEqual(r["primary"]["storm"]["hits"], 1)
        self.assertEqual(r["equal"]["equal"]["misses"], 1)
        self.assertEqual(r["below_threshold"]["storm"]["false_alarms"], 1)
        self.assertEqual(r["joint"]["joint"]["n"], 0)
        self.assertIn("Movimento da chuva", st.markdown(later))

    def test_latest_release_keeps_gap_and_rejected_gauge_is_not_used(self):
        self.source()
        self.issue()
        self.source(START+H, decision=NOW+H/2, missing=True)
        self.issue(now=NOW+H)
        self.observe(END, 0, quality="suspect")
        self.observe(END+H, 6)
        self.assertEqual(self.report()["pending"], 1)
        r = self.report(END+3*H)["prospective"]
        self.assertEqual(r["calendar"]["records"], 3)
        self.assertEqual(r["calendar"]["measured_records"], 1)
        self.assertEqual(r["gaps"]["events_without_signal"], 1)
        self.assertEqual(r["ablation"]["without_cape"]["n"], 0)

    def test_exclude_late_replay_and_records_after_cut(self):
        self.source(delay=H*.51)
        self.assertEqual(self.issue(closed=START), "missed_deadline")
        self.assertEqual(self.issue(st.sh.LOCK-H/2), "outside_window")
        self.assertEqual(self.issue(), "issued")
        self.assertIsNone(self.report(NOW-H)["first"])
        self.assertEqual(self.report()["prospective"]["calendar"]["records"], 0)

    def test_source_replay_never_counted_as_prospective(self):
        start = st.ex.LAUNCH+H
        self.source(start, decision=start-H)
        self.observe(start+H, 6)
        r = self.report()
        self.assertEqual(r["replay"]["primary"]["storm"]["hits"], 1)
        self.assertEqual(r["prospective"]["primary"]["storm"]["n"], 0)

    def test_integrity_and_clock_checked(self):
        self.source()
        self.issue()
        path, = self.folder.rglob("*.json.gz")
        item, _ = st.sh.unseal(path)
        item["rows"][0]["generated"] = s.iso(START)
        path.unlink()
        st.sh.seal(path, item)
        with self.assertRaisesRegex(ValueError, "incompatível"):
            self.report()

    def test_joint_comparison_uses_the_same_hour_even_with_a_missing_field(self):
        self.source()
        self.issue()
        self.observe(END, 6.)
        self.observe(END+H, 0.)
        rows = [dict(start=s.iso(t), sealed=s.iso(t-H/8), rows={POINT: v},
                     sources=dict(goes={"status": "received"}, glm={"status": "received"}))
                for t, v in ((START, image()), (END, dict(flashes=0, goes=None)))]
        with patch("lab.nowcast.issued", return_value=rows):
            r = st.report(self.data, self.folder, END+2*H, self.root)["prospective"]
        self.assertEqual(r["primary"]["storm"]["n"], 2)
        self.assertEqual(r["gaps"]["invalid_motion_or_flashes"], 1)
        for group in ("joint", "joint_below_threshold"):
            for score in r[group].values():
                self.assertEqual((score["n"], score["hits"]), (1, 1))

    def test_simultaneous_issued_inputs_only(self):
        def snapshot(start=START, sealed=NOW, status="received"):
            return dict(start=s.iso(start), sealed=s.iso(sealed), rows={POINT: image()},
                        sources=dict(goes={"status": status}, glm={"status": "received"}))
        with patch("lab.nowcast.issued", return_value=[snapshot(), snapshot(START+H/4)]):
            self.assertEqual(list(st.nowcasts(self.root, START, END)), [START])
        with patch("lab.nowcast.issued", return_value=[snapshot(status="stale_or_missing")]):
            self.assertEqual(st.nowcasts(self.root, START, END), {})
        with patch("lab.nowcast.issued", return_value=[snapshot(sealed=START)]):
            with self.assertRaisesRegex(ValueError, "tardia"):
                st.nowcasts(self.root, START, END)
