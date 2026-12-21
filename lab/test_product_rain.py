"""Contratos das três fontes, sem rede e sem chaves."""
from copy import deepcopy
from datetime import datetime, timedelta
from unittest import TestCase
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit
from zoneinfo import ZoneInfo

from . import product_rain as rain, sources as s
from .test_cemaden import FIRST, NOW, sample

START = datetime(2026, 12, 21, 10, tzinfo=s.UTC)
BEFORE = START - rain.HOUR


def daypart(start=START, amount=3.25):
    return dict(interval=dict(startTime=s.iso(start), endTime=s.iso(start + rain.WINDOW)),
                precipitation=dict(qpf=dict(quantity=amount, unit="MILLIMETERS")))


def cell(p, i, start=START):
    times = [(start + n * rain.HOUR).strftime("%Y-%m-%dT%H:%M") for n in range(1, 13)]
    data = dict(latitude=p["latitude"], longitude=p["longitude"], utc_offset_seconds=0,
                hourly_units=dict(time="iso8601", precipitation="mm"),
                hourly=dict(time=times, precipitation=[0, 1.5] + [i] * 10))
    if i:
        data["location_id"] = i
    return data


class Products(TestCase):
    def setUp(self):
        self.sites = rain.panel()
        self.cells = [cell(p, i) for i, p in enumerate(self.sites)]

    def test_site_order_and_zone(self):
        self.assertEqual([p["point_id"] for p in self.sites],
                         ["CM3321", "CM3064", "CM3886", "CM9091", "CM2997"])
        for p in self.sites:
            self.assertEqual(START.astimezone(ZoneInfo(p["timezone"])).hour, 7)

    def test_select_google_interval_across_midnight(self):
        night = START + rain.WINDOW
        payload = {"forecastDays": [{"daytimeForecast": daypart(), "nighttimeForecast": daypart(night, 0)},
                                    {"daytimeForecast": daypart(START + 2 * rain.WINDOW, 10)}]}
        self.assertEqual(rain.google_amount(payload, START), 3.25)
        self.assertEqual(rain.google_amount(payload, night), 0.)
        self.assertEqual(rain.google_amount(payload, START + 2 * rain.WINDOW), 10.)
        self.assertIsNone(rain.google_amount(payload, BEFORE))

    def test_rejections_count_only_the_reason(self):
        failures = {}
        wrong = daypart()
        wrong['precipitation']['qpf']['unit'] = 'INCHES'
        for item in (daypart(START - rain.WINDOW), daypart(START, None), wrong):
            self.assertIsNone(rain.google_amount(
                {"forecastDays": [{"daytimeForecast": item}]}, START, failures=failures))
        self.assertEqual(failures, {"missing_interval":1, "invalid_qpf":1, "invalid_unit":1})

    def test_no_invented_qpf(self):
        for x in (None, -1, False, "2", float("inf"), float("nan")):
            self.assertIsNone(rain.google_amount({"forecastDays": [{"daytimeForecast": daypart(START, x)}]}, START))
        wrong = daypart()
        wrong["precipitation"]["qpf"]["unit"] = "INCHES"
        short = daypart()
        short["interval"]["endTime"] = "2026-12-21T21:00:00Z"
        for bad in [None, {}, [daypart()], {"forecastDays": [{"daytimeForecast": wrong}]},
                    {"forecastDays": [{"daytimeForecast": short}]},
                    {"forecastDays": [{"daytimeForecast": daypart()}] * 2}]:
            self.assertIsNone(rain.google_amount(bad, START))

    @patch.object(s, "get")
    def test_one_request_and_twelve_ends(self, get):
        get.return_value = self.cells, "unused", BEFORE
        totals = rain.fetch_wn(self.sites, START)
        get.assert_called_once()
        query = parse_qs(urlsplit(get.call_args.args[0]).query)
        self.assertEqual(query["start_hour"], ["2026-12-21T11:00"])
        self.assertEqual(query["end_hour"], ["2026-12-21T22:00"])
        self.assertEqual(query["models"], ["google_weathernext3_ensemble_mean"])
        self.assertEqual(len(query["latitude"][0].split(",")), 5)
        self.assertEqual(totals, dict(zip(rain.IDS, [1.5, 11.5, 21.5, 31.5, 41.5])))

    @patch.object(s, "get")
    def test_bad_cells_do_not_contaminate_valid_site(self, get):
        self.cells[0]["hourly"]["time"][0] = "2026-12-21T10:00"
        self.cells[1]["hourly"]["precipitation"][3] = None
        self.cells[2]["location_id"] = 3
        self.cells[3]["hourly_units"]["precipitation"] = "inch"
        get.return_value = self.cells, "unused", BEFORE
        self.assertEqual(rain.fetch_wn(self.sites, START), {"CM2997": 41.5})
        for alter in (lambda c: c.update(latitude=0), lambda c: c.update(utc_offset_seconds=-10800),
                      lambda c: c["hourly"]["precipitation"].pop(),
                      lambda c: c["hourly"]["precipitation"].__setitem__(0, True)):
            data = deepcopy(self.cells)
            alter(data[4])
            get.return_value = data, "unused", BEFORE
            self.assertEqual(rain.fetch_wn(self.sites, START), {})

    @patch.object(s, "get")
    def test_no_retry_no_late_data(self, get):
        get.side_effect = TimeoutError()
        self.assertEqual(rain.fetch_wn(self.sites, START), {})
        get.assert_called_once()
        get.side_effect = None
        get.return_value = self.cells, "unused", START
        self.assertEqual(rain.fetch_wn(self.sites, START), {})
        get.return_value = self.cells[:-1], "unused", BEFORE
        self.assertEqual(rain.fetch_wn(self.sites, START), {})
        for start in (START.replace(tzinfo=None), START + timedelta(minutes=1)):
            with self.assertRaises(ValueError):
                rain.fetch_wn(self.sites, start)

    @patch.object(s, "get")
    def test_observed_complete_windows_only(self, get):
        start = FIRST - rain.HOUR
        good, dry, missing, wrong = map(sample, self.sites[:4])
        good["acumulados"][0][0] = 1.
        good["acumulados"][1][11] = 2.
        good["acumulados"][1][12] = 50.  # fora do intervalo
        dry["acumulados"][1][1] = 0.
        missing["acumulados"][1][11] = None
        wrong["estacao"]["idEstacao"] = 0
        get.side_effect = [(x, "unused", NOW) for x in [good, dry, missing, wrong]] + [TimeoutError()]
        self.assertEqual(rain.observations(self.sites, start, start + 13 * rain.HOUR), {})
        get.assert_not_called()
        self.assertEqual(rain.observations(self.sites, start, NOW), {"CM3321": 5.3, "CM3064": 0.})
        self.assertEqual(get.call_count, 5)
