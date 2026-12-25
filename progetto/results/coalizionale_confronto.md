# Minimal set: approccio coalizionale (Shapley) e strategico (punto 1)

| grafo | metodo | esecuzioni | dim_media | dim_min | dim_max | insiemi_distinti | ms_medi |
|---|---|---|---|---|---|---|---|
| Assignment (3-regular, 20 nodes) | Shapley v_archi (formula) | 1 | 13.0 | 13 | 13 | 1 | 0.1 |
| Assignment (3-regular, 20 nodes) | Shapley v_protetti (formula) | 1 | 13.0 | 13 | 13 | 1 | 0.1 |
| Assignment (3-regular, 20 nodes) | Shapley v_copertura (MC, 1000) | 20 | 13.2 | 13 | 14 | 18 | 26.4 |
| Assignment (3-regular, 20 nodes) | Random order (reference) | 20 | 12.8 | 12 | 14 | 19 | 0.0 |
| Regular (d=3, n=100) | Shapley v_archi (formula) | 1 | 62.0 | 62 | 62 | 1 | 0.2 |
| Regular (d=3, n=100) | Shapley v_protetti (formula) | 1 | 62.0 | 62 | 62 | 1 | 0.3 |
| Regular (d=3, n=100) | Shapley v_copertura (MC, 1000) | 20 | 62.4 | 60 | 65 | 20 | 123.4 |
| Regular (d=3, n=100) | Random order (reference) | 20 | 63.6 | 61 | 66 | 20 | 0.2 |
| Erdős-Rényi (n=100, p=0.04) | Shapley v_archi (formula) | 1 | 55.0 | 55 | 55 | 1 | 0.3 |
| Erdős-Rényi (n=100, p=0.04) | Shapley v_protetti (formula) | 1 | 55.0 | 55 | 55 | 1 | 0.3 |
| Erdős-Rényi (n=100, p=0.04) | Shapley v_copertura (MC, 1000) | 20 | 54.7 | 53 | 56 | 20 | 132.1 |
| Erdős-Rényi (n=100, p=0.04) | Random order (reference) | 20 | 59.5 | 55 | 64 | 20 | 0.2 |
| Barabási-Albert (n=100, m=2) | Shapley v_archi (formula) | 1 | 45.0 | 45 | 45 | 1 | 0.2 |
| Barabási-Albert (n=100, m=2) | Shapley v_protetti (formula) | 1 | 45.0 | 45 | 45 | 1 | 0.3 |
| Barabási-Albert (n=100, m=2) | Shapley v_copertura (MC, 1000) | 20 | 44.5 | 43 | 46 | 19 | 134.0 |
| Barabási-Albert (n=100, m=2) | Random order (reference) | 20 | 50.5 | 45 | 56 | 20 | 0.3 |
| Assignment (3-regular, 20 nodes) | BRD | 20 | 12.9 | 12 | 14 | 19 | 0.1 |
| Assignment (3-regular, 20 nodes) | Fictitious Play | 20 | 12.8 | 12 | 14 | 19 | 0.4 |
| Assignment (3-regular, 20 nodes) | Regret Matching | 20 | 12.8 | 12 | 14 | 19 | 4.1 |
| Regular (d=3, n=100) | BRD | 20 | 63.0 | 60 | 66 | 20 | 0.5 |
| Regular (d=3, n=100) | Fictitious Play | 20 | 61.9 | 61 | 65 | 20 | 2.5 |
| Regular (d=3, n=100) | Regret Matching | 20 | 62.3 | 60 | 65 | 20 | 45.6 |
| Erdős-Rényi (n=100, p=0.04) | BRD | 20 | 59.0 | 55 | 63 | 20 | 0.5 |
| Erdős-Rényi (n=100, p=0.04) | Fictitious Play | 20 | 55.4 | 54 | 58 | 20 | 3.5 |
| Erdős-Rényi (n=100, p=0.04) | Regret Matching | 20 | 56.2 | 54 | 60 | 20 | 113.4 |
| Barabási-Albert (n=100, m=2) | BRD | 20 | 50.5 | 45 | 56 | 20 | 0.6 |
| Barabási-Albert (n=100, m=2) | Fictitious Play | 20 | 44.8 | 43 | 47 | 20 | 3.0 |
| Barabási-Albert (n=100, m=2) | Regret Matching | 20 | 45.5 | 44 | 47 | 20 | 147.2 |
