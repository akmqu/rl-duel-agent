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
  - `play_visual.py` - wizualizacja pojedynku i treningu agenta
- `experiments/` - skrypty uruchamiające eksperymenty
  - `run_baselines.py` - porównanie agentów bazowych
  - `train_q.py` - uczenie agenta Q-learning i porównanie z agentami bazowymi
- `tests/` - testy zasad działania środowiska
- `results/` - zapisane wyniki (`baselines.csv`, `q_training.csv`, `q_comparison.csv`)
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

Przebieg uczenia i wyniki porównania są zapisywane odpowiednio w `results/q_training.csv` i `results/q_comparison.csv`.

Wyniki są powtarzalne, bo używam stałego ziarna losowego (`SEED` w `src/config.py`).

Testy zasad gry:

```
python tests/test_environment.py
```

### Wizualizacja

![Wizualizacja pojedynku i postępu treningu w Pygame](photo/trening.png)

Uruchomienie symulacji graficznej z głównego katalogu projektu:

```
python src/play_visual.py
```

Różnica między trybem treningu a grą:

- **Trening (`[T]`)** - agent uczy się podczas pojedynków: czasem wybiera losową akcję (eksploracja), a po każdym kroku aktualizuje tablicę Q. Przeciwnik jest losowany spośród agresywnego i obronnego.
- **Gra (`[G]`)** - uczenie i eksploracja są wyłączone. Agent wybiera akcję o najwyższej znanej wartości Q (przy remisie rozstrzyga losowo), bez uczenia wartości Q na podstawie nagród. Przeciwnika wybiera się klawiszami `[1]`, `[2]` lub `[3]`.

Tablica Q jest przechowywana tylko w pamięci bieżącego uruchomienia programu i nie jest zapisywana do pliku. Po uruchomieniu program zaczyna z pustą tablicą. Aby sprawdzić wytrenowanego agenta, trzeba nacisnąć `[T]`, a następnie `[G]` bez resetowania go klawiszem `[N]`.

Sterowanie klawiaturą:

- `[T]` - rozpoczęcie treningu agenta Q-learning
- `[G]` - rozpoczęcie gry bez treningu
- `[1]`, `[2]`, `[3]` - wybór przeciwnika: agresywnego, obronnego lub losowego
- `[N]` - reset agenta, statystyk i bieżącej rozgrywki
- `[SPACJA]` - pauza lub wznowienie
- `[↑/↓]` - zwiększenie lub zmniejszenie szybkości symulacji

## Status

Etap E2: środowisko, agenci bazowi i pierwsza wersja agenta uczącego się.

