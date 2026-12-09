"""Read-aloud buttons for the web page, using the browser's built-in voice.

Nothing to install and no API calls: the browser does the speaking.
"""

import json

_PLAYER = """<!doctype html>
<style>
  body { margin: 0; font-family: sans-serif; }
  button { font: inherit; padding: .45rem .9rem; margin-right: .5rem; border: 1px solid #bbb;
           border-radius: .5rem; background: #fff; cursor: pointer; }
  button:disabled { cursor: default; opacity: .5; }
</style>
<button id="read">🔊 Read aloud</button><button id="stop">⏹ Stop</button>
<script>
const story = __STORY__;
const read = document.getElementById("read"), stop = document.getElementById("stop");

if (!("speechSynthesis" in window)) {
  read.disabled = stop.disabled = true;
  read.textContent = "This browser can't read aloud";
} else {
  const voice = window.speechSynthesis;
  voice.cancel();  // a new or changed story silences the old one
  read.onclick = () => {
    voice.cancel();
    // One sentence at a time: some browsers cut off very long passages.
    for (const line of story.match(/[^.!?\\n]+[.!?]*["”']*/g) || []) {
      if (!line.trim()) continue;
      const words = new SpeechSynthesisUtterance(line.trim());
      words.rate = 0.9;  // a little slower, for bedtime
      voice.speak(words);
    }
  };
  stop.onclick = () => voice.cancel();
  window.addEventListener("pagehide", () => voice.cancel());
}
</script>
"""


def player_html(story: str) -> str:
    """HTML for the buttons. The story is model output, so it goes in as escaped data only."""
    spoken = story.replace("*", "").replace("#", "")  # don't read markdown symbols out loud
    data = json.dumps(spoken).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return _PLAYER.replace("__STORY__", data)
