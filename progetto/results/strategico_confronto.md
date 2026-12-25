# Confronto dei tre algoritmi del punto 1 (20 seed per cella)

| grafo | algoritmo | convergenze | minimali | iter_media | iter_max | dim_media | dim_min | dim_max | insiemi_distinti | ms_medi |
|---|---|---|---|---|---|---|---|---|---|---|
| Assignment (3-regular, 20 nodes) | BRD | 20 | 20 | 1.9 | 2 | 12.9 | 12 | 14 | 19 | 0.1 |
| Assignment (3-regular, 20 nodes) | Fictitious Play | 20 | 20 | 16.0 | 23 | 12.8 | 12 | 14 | 19 | 0.4 |
| Assignment (3-regular, 20 nodes) | Regret Matching | 20 | 20 | 103.0 | 388 | 12.8 | 12 | 14 | 19 | 4.7 |
| Regular (d=3, n=100) | BRD | 20 | 20 | 2.0 | 2 | 63.0 | 60 | 66 | 20 | 0.5 |
| Regular (d=3, n=100) | Fictitious Play | 20 | 20 | 23.1 | 35 | 61.9 | 61 | 65 | 20 | 2.6 |
| Regular (d=3, n=100) | Regret Matching | 20 | 20 | 241.2 | 1593 | 62.3 | 60 | 65 | 20 | 48.4 |
| Erdős-Rényi (n=100, p=0.04) | BRD | 20 | 20 | 2.0 | 2 | 59.0 | 55 | 63 | 20 | 0.5 |
| Erdős-Rényi (n=100, p=0.04) | Fictitious Play | 20 | 20 | 29.7 | 41 | 55.4 | 54 | 58 | 20 | 3.5 |
| Erdős-Rényi (n=100, p=0.04) | Regret Matching | 20 | 20 | 591.2 | 1358 | 56.2 | 54 | 60 | 20 | 120.7 |
| Barabási-Albert (n=100, m=2) | BRD | 20 | 20 | 2.0 | 2 | 50.5 | 45 | 56 | 20 | 0.6 |
| Barabási-Albert (n=100, m=2) | Fictitious Play | 20 | 20 | 23.9 | 43 | 44.8 | 43 | 47 | 20 | 3.1 |
| Barabási-Albert (n=100, m=2) | Regret Matching | 20 | 20 | 718.6 | 2418 | 45.5 | 44 | 47 | 20 | 161.2 |
