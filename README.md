# ECO346 Lab Exam: FA24-BED-029

Hafiz Zohaib Arshad, Section A. Language: Python.

N = 29, so the world change is **W1** (N is odd) and the district change is **D2** (29 mod 3 = 2). Focus country: 29, Brunei Darussalam. Focus district: 29, Swat.

Run from the repository root:

```sh
pip install geopandas matplotlib mapclassify
python code/lab.py
```

The script reads the data from the course repository and writes the figures to `figures/`.

## W1: solar share in 2018 beside 2023

![Solar share of electricity, 2018 and 2023](figures/w1_solar_2018_2023.svg)

Both maps use Equal Earth (EPSG:8857), the same palette and the same limits, 0 to 50%.

| Result | 2018 | 2023 |
|---|---:|---:|
| Map units with a value (key: ISO_A3_EH) | 171 | 169 |
| Brunei's solar share (%) | 0.0 | 0.0 |

**Result against prediction.** I predicted about the same count, and about 0.0% for Brunei. The result is 171 map units in 2018 against 169 in 2023, and Brunei is 0.0% in both years. What I missed is that Ukraine and Lesotho have 2018 values but no 2023 values, so they are colored in 2018 and gray in 2023. The Chapter 7 idea is the join: gray means missing data, not zero. The shared color scale also matters. With limits of 0 to 50 on both maps, 2018 looks darker because the mean share was 1.7% then and 4.8% in 2023.

## D2: seven Fisher-Jenks classes beside five

![Five and seven Fisher-Jenks classes](figures/d2_five_seven_classes.svg)

A household is food insecure if `fies_raw` is 4 or more. Shares are weighted by `hhweight`. Gilgit-Baltistan, Azad Jammu and Kashmir and five Balochistan districts are gray (not surveyed). Black dots mark the 7 districts with fewer than 50 households.

| Classes | Minimum | Upper breaks (%) | Swat (11.8%) |
|---|---:|---|---|
| Five | 0.66 | 7.49, 14.80, 23.03, 31.97, 58.78 | Class 2 |
| Seven | 0.66 | 4.73, 10.44, 16.86, 23.87, 31.97, 41.10, 58.78 | Class 3 |

**Result against prediction.** I predicted class 3, and Swat is in class 3 of seven (10.44 to 16.86). It was in class 2 of five (7.49 to 14.80). I was right because the two crowded low classes, with 78 districts, were split into narrower ones: the first break fell from 7.49 to 4.73. I missed that the top also split, at 41.10, so the five highest districts are now in two classes. The Chapter 7 idea is classification: Swat is 11.8% on both maps, and only the breaks changed.
