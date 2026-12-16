# Uczenie agenta walki w pojedynku

Projekt na przedmiot *Uczenie się ze wzmocnieniem* (WEiI PRz, 2026/2027).
Autor: Alina Skyba, nr albumu 181628.

## Opis

Prosta gra 2D (widok z boku), w której dwóch wojowników walczy na jednej linii.
Jedno trafienie mieczem kończy pojedynek. Agent uczy się za pomocą algorytmu
Q-learning, kiedy się zbliżyć, kiedy zaatakować, a kiedy zablokować cios lub zrobić unik.
Jego wyniki porównuję z prostymi agentami bazowymi (losowy, "zawsze atakuj", heurystyka).

## Struktura repozytorium

- `src/` - kod źródłowy
  - `config.py` - wszystkie ustawienia gry w jednym miejscu
  - `fighter.py` - wojownik (faza i licznik czasu)
  - `environment.py` - arena i zasady jednego kroku (`reset`, `step`)
  - `opponents.py` - przeciwnicy sterowani skryptem (agresywny, obronny, losowy)
  - `agents.py` - agenci bazowi
  - `qlearning.py` - agent uczący się (Q-learning)
- `experiments/` - skrypty uruchamiające eksperymenty
  - `run_baselines.py` - porównanie agentów bazowych
  - `train_q.py` - uczenie agenta Q-learning i porównanie z agentami bazowymi
- `results/` - zapisane wyniki (np. `baselines.csv`)
- `raport/` - sprawozdanie w LaTeX-u

## Instalacja

Potrzebny jest Python 3. W głównym katalogu projektu:

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Na Linuksie zamiast drugiej linii: `source .venv/bin/activate`.

## Uruchomienie

Wszystkie polecenia uruchamiamy z głównego katalogu projektu.

Porównanie agentów bazowych (wyniki zapisują się w `results/baselines.csv`):

```
python experiments/run_baselines.py
```

Uczenie agenta Q-learning i porównanie z agentami bazowymi (kilka sekund):

```
python experiments/train_q.py
```

Wyniki są powtarzalne, bo używam stałego ziarna losowego (`SEED` w `src/config.py`).

Testy zasad gry:

```
python tests/test_environment.py
```
## Status

Etap E2: środowisko, agenci bazowi i pierwsza wersja agenta uczącego się.

