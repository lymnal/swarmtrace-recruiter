# SwarmTrace

**Trace a correction from the first message to the artifact someone actually changed.**

[Open the interactive demo →](https://lymnal.github.io/swarmtrace-recruiter/)

I built the investigator workbench for a three-person team at the [AI Swarm Dynamics Hackathon](https://swarmchasing.com/logistics/). The workbench brings chat, tool output, and resulting artifacts into one timeline so a reviewer can see which parts of an agent's account are supported by evidence.

## Replay the fictional case

From a fresh checkout, run one command with Python 3.8 or newer. It uses only the standard library.

```sh
python3 replay.py
```

Five records trace a disputed pickup time from chat to the calendar and two artifact snapshots. Each finding lists its evidence IDs. The board shows a correction, and the printed handout still shows the old time. A reply in chat establishes what an agent promised. The snapshots establish what actually changed.

To challenge the result, edit only E05’s `after` time in `fixtures/pickup.json` from `16:00` to `15:00` and run the command again. Only the handout verdict changes. Use `python3 replay.py --write-page` to refresh the static timeline from the same evidence. Open `index.html` directly to review it offline. Run `python3 -m unittest` to check that the committed page matches the fixture and that the counterfactual changes one finding.

All records, messages, timestamps, and artifacts in this repository were created for this demonstration. The example demonstrates my workbench design. The research project used the [AI Village dataset from AI Digest](https://huggingface.co/datasets/aidigestorg/ai-village).

[Ethan Sam](https://ethansam.io/) · [LinkedIn](https://www.linkedin.com/in/ethansam)
