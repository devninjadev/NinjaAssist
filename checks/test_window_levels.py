import math
from pathlib import Path
from random import Random
from statistics import fmean
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'plugins/ninjaassist/skills/portfolio-backtest/scripts'))
from backtest import window_levels

class WindowLevels(unittest.TestCase):
    def test_equal_to_original_windows(self):
        rng = Random(2)
        for seq in ([10.] * 700, [1 + i % 11 * 2.**-52 for i in range(700)],
                    [2.**rng.randint(-1074,900)*rng.uniform(1,1.9) for _ in range(700)]):
            for size in (1,17,63,64,65,100,250,699):
                for kind, fn in [('sma', fmean), ('drawdown', max)]:
                    with self.subTest(size=size, kind=kind):
                        self.assertEqual(list(window_levels(seq,size-1,len(seq)-1,size,kind)),
                                         [fn(seq[i-size+1:i+1]) for i in range(size-1,len(seq))])

if __name__ == '__main__':
    unittest.main()
