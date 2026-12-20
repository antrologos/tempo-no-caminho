from datetime import datetime, timedelta, timezone
from unittest import TestCase

from .models import Example, convex_stack
from .report import labels


class Candidates(TestCase):
    def test_weighting(self):
        t = datetime(2026, 1, 1, tzinfo=timezone.utc)
        def sample(x):
            return [Example(t, t+timedelta(hours=i), t+timedelta(hours=i),
                            "Sul", "BR", "0-1h", x(i%2), i%2, "a") for i in range(100)]
        for xs, expected in [(lambda y:(y,1-y), .99), (lambda y:(y,y), .50)]:
            weights = convex_stack(sample(xs), lambda r:r.x)
            self.assertAlmostEqual(sum(weights), 1.)
            self.assertAlmostEqual(weights[0], expected, places=3)
            self.assertGreaterEqual(min(weights), 0.)

    def test_high_probability_and_zero(self):
        def cases(p, mm, obs):
            f = {"provider_probability":p,"precipitation_mm":mm}
            return {k:(x,y) for k,x,y,_ in labels(f,{"precipitation_mm":obs},"INMET","best_match")}
        key = "provider_high_zero"
        self.assertEqual(cases(.5,0,None)[key], (.5,None))
        self.assertEqual(cases(.8,0,.2)[key], (.8,1))
        self.assertEqual(cases(.8,0,.1)[key], (.8,0))
        self.assertNotIn(key, cases(.8,None,.2))
        self.assertNotIn(key, cases(.49,0,0))
        self.assertNotIn(key, cases(.8,.1,0))

    def test_thunder_does_not_imply_rain_at_station(self):
        for code in (95, 96, 97, 99):
            events = {k:(x,y) for k,x,y,_ in labels({"weather_code":code},
                      {"thunder":True,"rain":False},"NOAA-AWC","ecmwf_ifs","instant")}
            self.assertEqual(events["thunder"], (1,True))
            self.assertEqual(events["rain_present_wmo"], (None,False))
            self.assertEqual(events["fog"], (0,None))
