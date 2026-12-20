"""Contratos da Weather API por minuto com respostas inteiramente simuladas."""
from datetime import datetime, timedelta, timezone
from http.client import IncompleteRead
from io import BytesIO
from unittest import TestCase
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit

from . import google_minutes as gm


TARGET = datetime(2026, 12, 21, tzinfo=timezone.utc)
START = "2026-12-21T00:00:00Z"
STOP = "2026-12-21T00:02:00Z"


def segment(kind="RAIN", start=START, end=STOP, **fields):
    return dict(timeFrame=dict(startTime=start, endTime=end), type=kind, **fields)


def check(*segments, **extra):
    return gm.predict(dict(segments=list(segments), **extra), TARGET)


class MinuteSegments(TestCase):
    def test_availability_uses_receipt_including_fraction_and_does_not_return_weather(self):
        received = TARGET + timedelta(seconds=17, microseconds=123456)

        def at(m, ns="123456000"):
            return (received + timedelta(minutes=m)).strftime("%Y-%m-%dT%H:%M:%S") + "." + ns + "Z"

        payload = dict(segments=[
            segment("NONE", at(15), at(30)),  # início incluso, fim exclusivo
            segment("RAIN", at(30, "123456001"), at(45)),
            segment("HAIL", at(50), at(60, "123456001")),
            segment("RAIN", at(90), at(120)),
        ], nextPageToken="more")
        self.assertEqual(gm.available(payload, received), (15, 60))
        payload["segments"].append(segment("NONE", at(59), at(61)))
        self.assertEqual(gm.available(payload, received), (15,))
        payload["overallPredictionTimeframe"] = dict(startTime=at(16), endTime=at(120))
        self.assertEqual(gm.available(payload, received), ())
        self.assertIsNone(gm.predict(payload, received))

    def test_availability_requires_valid_categories_and_an_explicit_clock(self):
        for kind in ("NONE", "RAIN"):
            payload = dict(segments=[segment(kind, START, "2026-12-21T03:00:00Z")])
            self.assertEqual(gm.available(payload, TARGET), (15, 30, 60, 120))
            self.assertEqual(gm.available(payload, TARGET.replace(tzinfo=None)), ())
        for bad in (None, {}, {"segments": []},
                    {"segments": [segment("NONE", START, "2026-12-21T03:00:00Z", probability=20)]}):
            self.assertEqual(gm.available(bad, TARGET), ())

    def test_only_explicit_event_type(self):
        for kind in ("RAIN", "HAIL", "SNOW"):
            self.assertIs(check(segment(kind)), True)
        self.assertIs(check(segment("NONE")), False)
        self.assertIs(check(segment("RAIN", intensity="MID_LIGHT", probability=12,
                                    qpf={"quantity": 0, "unit": "MILLIMETERS"})), True)
        for kind in (None, "", "DOMINANT_PRECIPITATION_TYPE_UNSPECIFIED", "NEW", []):
            self.assertIsNone(check(segment(kind, probability=95, intensity="HEAVY",
                                            qpf={"quantity": 40, "unit": "MILLIMETERS"})))
        missing = segment(probability=0, qpf={"quantity": 0})
        del missing["type"]
        self.assertIsNone(check(missing))

    def test_time_boundaries_offsets_and_page(self):
        old = segment("NONE", "2026-12-20T23:58:00Z", START)
        future = segment("HAIL", STOP, "2026-12-21T00:04:00Z")
        event = segment("RAIN", "2026-12-20T21:00:00-03:00", STOP)
        self.assertIs(check(future, old, event, nextPageToken="more"), True)
        self.assertIsNone(check(old, future, nextPageToken="more"))
        self.assertIsNone(check(segment(start="2026-12-21T00:00:00.000000001Z")))
        self.assertIs(check(segment(start="2026-12-20T23:59:59.999999999Z",
                                    end="2026-12-21T00:00:00.000000001Z")), True)
        self.assertIsNone(check(event, overallPredictionTimeframe=old["timeFrame"]))
        self.assertIsNone(check(event, overallPredictionTimeframe={"startTime": START}))

    def test_ambiguous_and_conflicting(self):
        self.assertIsNone(check(segment(), segment()))
        self.assertIsNone(check(segment("NONE"), segment("RAIN")))
        self.assertIsNone(check(segment("HAIL"), segment("NONE")))
        for fields in (dict(intensity="LIGHT"), dict(probability=2), dict(qpf={"quantity": 2}),
                       dict(snowfallAmount={"quantity": 1})):
            self.assertIsNone(check(segment("NONE", **fields)))
        for fields in (dict(probability=0), dict(probability=101), dict(probability=True),
                       dict(intensity="NO_INTENSITY"), dict(qpf={"quantity": -1}),
                       dict(qpf={"quantity": float("nan")}), dict(qpf=[])):
            self.assertIsNone(check(segment("RAIN", **fields)))

    def test_missing_and_invalid(self):
        for payload in (None, [], {}, {"segments": None}, {"segments": []}, {"segments": [None]},
                        {"segments": ["invalid"]}, {"segments": [{"type": "NONE"}]}):
            self.assertIsNone(gm.predict(payload, TARGET))
        for stamp in (None, "", START[:-1], STOP, START[:-1]+"+02:60", "2026-12-32T00:00:00Z"):
            self.assertIsNone(check(segment(start=stamp)))
        for target in (None, TARGET.replace(tzinfo=None), TARGET+timedelta(minutes=1),
                       TARGET+timedelta(microseconds=1), TARGET.astimezone(timezone(timedelta(hours=1)))):
            self.assertIsNone(gm.predict({"segments": [segment()]}, target))


class MinuteTransport(TestCase):
    def setUp(self):
        self.site = gm.sites()[0]
        stub = patch.object(gm, "build_opener")
        self.builder = stub.start()
        self.addCleanup(stub.stop)
        self.get = self.builder.return_value.open
        self.response = self.get.return_value.__enter__.return_value
        self.response.status = 200
        self.secret = "synthetic-only"

    def test_panel(self):
        panel = gm.sites()
        self.assertEqual([site["station_id"] for site in panel],
                         ["SBEG", "SBRF", "SBBR", "SBGL", "SBCT"])
        for site in panel:
            self.assertEqual(set(site), {"station_id", "latitude", "longitude", "altitude_m"})
        with patch.object(gm.sources, "points", return_value=[]):
            with self.assertRaises(ValueError):
                gm.sites()

    def test_one_request_header_and_no_redirect(self):
        self.response.read.return_value = b'{"segments":[],"nextPageToken":"more"}'
        self.assertEqual(gm.fetch(self.site, self.secret)["segments"], [])
        self.get.assert_called_once()
        (request,), kwargs = self.get.call_args
        self.assertEqual(kwargs, {"timeout": 10})
        self.assertEqual(request.get_method(), "GET")
        self.assertEqual(request.full_url.split("?")[0], "https://weather.googleapis.com/v1/forecast/minutes:lookup")
        self.assertNotIn(self.secret, request.full_url)
        headers = dict((k.lower(), v) for k, v in request.header_items())
        self.assertEqual(headers["x-goog-api-key"], self.secret)
        self.assertEqual(headers["cache-control"], "no-store")
        self.assertEqual(parse_qs(urlsplit(request.full_url).query),
                         {"location."+k: [str(self.site[k])] for k in ("latitude", "longitude")})
        self.response.read.assert_called_once_with(gm.MAX_BYTES+1)
        self.assertIsNone(self.builder.call_args.args[0].redirect_request(request, None, 302, "", {}, "https://invalid"))

    def test_no_network_on_bad_input(self):
        for secret in (None, "", " ", "invalid\r\nheader"):
            self.assertIsNone(gm.fetch(self.site, secret))
        for site in ({}, None, dict(self.site, latitude=91), dict(self.site, longitude=float("inf"))):
            self.assertIsNone(gm.fetch(site, self.secret))
        self.get.assert_not_called()

    def test_no_retry_or_echo_on_failure(self):
        for error in (TimeoutError(self.secret), IncompleteRead(b"bad"),
                      HTTPError(gm.URL, 403, self.secret, {}, BytesIO())):
            self.get.side_effect = error
            self.assertIsNone(gm.fetch(self.site, self.secret))
        self.assertEqual(self.get.call_count, 3)

    def test_failure_counter_is_bounded_and_never_includes_error_text(self):
        failures = {}
        for code in (400, 401, 403, 404, 429, 418, 451, 500, 503, 302):
            self.get.side_effect = HTTPError(self.secret, code, self.secret,
                                             {"detail": self.secret}, BytesIO(self.secret.encode()))
            self.assertIsNone(gm.fetch(self.site, self.secret, failures=failures))
        for err in (TimeoutError(self.secret), IncompleteRead(self.secret.encode())):
            self.get.side_effect = err
            self.assertIsNone(gm.fetch(self.site, self.secret, failures=failures))
        self.get.side_effect = None
        self.response.read.return_value = self.secret.encode()
        self.assertIsNone(gm.fetch(self.site, self.secret, failures=failures))
        self.response.status = 403
        self.assertIsNone(gm.fetch(self.site, self.secret, failures=failures))
        self.assertEqual(failures, dict(http_400=1, http_401=1, http_403=2, http_404=1,
                                        http_429=1, http_4xx=2, http_5xx=2, http_other=1,
                                        network=2, invalid=1))
        self.assertEqual(self.get.call_count, 14)

    def test_bad_response(self):
        for data in (b"", b"[]", b'{"segments":[],"segments":[]}', b" "*gm.MAX_BYTES+b"{}"):
            self.response.read.return_value = data
            self.assertIsNone(gm.fetch(self.site, self.secret))
        self.response.status = 302
        self.response.read.return_value = b'{"segments":[]}'
        self.assertIsNone(gm.fetch(self.site, self.secret))
