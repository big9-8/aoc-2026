import pandas as pd
import math

if __name__ == "__main__":
    with open('day1/id_list.txt') as f:
        txt = f.readlines()

    num_series = pd.Series([int(e) for e in txt])
    counts = num_series.value_counts()
    top = counts[0:3]
    print(top)

    ans = math.prod(top.index)
    print("ans pt1: "+str(ans))

    bot = counts[-3:]
    print(bot)
    ans2 = math.prod(bot.index)
    print("ans pt2: "+str(ans2))