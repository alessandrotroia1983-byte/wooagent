# SkiCoach (prototipo)

Analisi video di discese di sci alpino (slalom, gigante, SuperG, libera) e linea ideale tra i pali.
Target finale: app **Android**. Qui c'e' il motore di analisi in Python, collaudato su video sintetici.

## Cosa funziona (testato: `python -m pytest tests`)
- `video.py`: pali rossi/blu per colore, sciatore con sottrazione dello sfondo, omografia pixel -> metri.
- `line_optimizer.py`: linea di minor tempo tra i pali (modello curvatura/velocita'), per disciplina.
- `compare.py`: scostamento in metri dalla linea ideale e giudizio "troppo larga / troppo chiusa" per porta.
- `cli.py`: `python -m skicoach.cli video.mp4 --discipline slalom --calib calib.json`
  (`calib.json` = almeno 4 punti noti sulla neve: pixel e metri).

## Limiti noti (onesti)
- Testato solo su video sintetici. Mai provato su filmati veri di gara.
- Camera ferma su treppiede. Niente movimento camera / panoramica.
- **Il tempo perso per porta non e' affidabile**: il modello vede lunghezza e curvatura, non la perdita di
  velocita' per arrivare male al palo successivo. Prima da correggere (fase 3).
- Velocita' da una sola camera: stime, non misure. Servono scala reale e GPS per tarare.
- Parametri per disciplina (`course.py`) indicativi, da tarare con gli allenatori.
- App Android non ancora creata (SDK non disponibile nell'ambiente di sviluppo).

## Passi successivi
1. Provare su 5-10 video veri tuoi e correggere il rilevamento dei pali (neve, ombre, pali di colori diversi).
2. Modello del tempo perso che tenga conto dell'ingresso al palo successivo; tarare sui cronometri.
3. Portare su Android (Kotlin, CameraX, OpenCV Android, MediaPipe) con le stesse regole.
