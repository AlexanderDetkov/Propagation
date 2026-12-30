# Spatial alignment

Two columns of 20 positions are connected by one horizontal fact. Starting at a person, identify their neighbor in the other column. The three settings use seats, homes and lockers.

If the start is $h$ vertical links from the bridge, the target path has $2h+1$ facts. The measured lengths are 1, 3, 5 and 7. Depth depends on whether intermediate displacements can be represented.

![Spatial alignment compared with strict order and equivalence](results/accuracy.png)

At three facts Kimi K3 scored 89.2% on equivalence and 52.2% on spatial alignment. This pilot includes two models and one extra fact per world compared with the main study. It stays separate from the three-model average.

The [scores](results/scores.txt) use both name orders and three settings. Run `python3 experiment.py plot` here to rebuild the figure.
