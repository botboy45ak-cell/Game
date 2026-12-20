# Chapters 0 to 2: beat sheets (milestone M1)

This is the production sheet for the first ten minutes of the game. Each beat is one
camera idea, one action and one or two spoken lines. Any row can become a scene or a
cut. Keep narration short: the player reads it while the camera moves.

Scene files: `scenes/kurukshetra.tscn` (the field), `scenes/sarovar.tscn` (the lake at
dawn). Chapter 0 happens in the field. Chapter 1 happens in the same field, between the
two armies. Chapter 2 happens on the field with the Kaurava line close.

Line count aim: 9 lines for chapter 0, 12 for chapter 1, 8 for chapter 2. All lines in
English, plain and spoken, no stage directions inside the spoken text.

---

## Chapter 0: The Field Between Armies (doubt)

Goal: show the two armies, put Arjuna and Krishna in the chariot, and end with Arjuna
putting the bow down. No combat.

| # | Place | Camera | What happens | Spoken line |
|---|---|---|---|---|
| 0.1 | Field, far side | High wide, slow push in over the left army | Dawn. Blue banners on the left, red on the right. Dust in the light. | "Two armies. One field. One family." |
| 0.2 | Field, far side | Low through the spears of the Kaurava line | We look across at the Pandava line. Helmets, shields, horses. | "On the other side stand the men who taught me to fight." |
| 0.3 | Hero chariot | Tracking at horse height from the front, then around to the side | Krishna on the reins, Arjuna standing with the Gandiva. The parasol turns in the wind. | "Krishna, take me between the lines." |
| 0.4 | Between the armies | Chariot-mounted camera, slow forward glide | Wheels, dust, the shadow of the parasol crossing the ground. | "No one has driven here before." |
| 0.5 | Between the armies | Slow pan across faces: Bhishma, Drona, cousins | Arjuna's hands tighten on the bow. | "Bhishma. My grandsire. He held me as a child." |
| 0.6 | Same | Close on Arjuna's face, three-quarter | His breath shortens. The bow lowers by a hand. | "Drona. My teacher. He gave me the bow." |
| 0.7 | Same | Push in past Krishna's shoulder to the far line | The red line fills the frame. | "And there, my cousins. All of them mine." |
| 0.8 | Same | Low, Arjuna's hand and the bow, then tilt up to his face | The bow drops to his side. | "I cannot do this." |
| 0.9 | Same | Two-shot, Arjuna seated in the chariot, Krishna turned on the reins | Krishna looks back. Silence, wind, then the chapter card. | "Then sit. And listen." |

Assets needed: chariot (done), Arjuna (done), Krishna (in build), two armies (done),
banners (done), dust motes (small particle pass), chapter card text.

---

## Chapter 1: The Song of Duty (resolve)

Goal: the Gita as a playable conversation. Three exchanges, three answers each, camera
sweeps that answer the line. Each choice sets focus: duty, devotion, knowledge.

| # | Place | Camera | What happens | Spoken line |
|---|---|---|---|---|
| 1.1 | Between the armies | Orbit around the chariot, slow | Krishna steps down and stands beside the wheel. | "You grieve for those who do not need your grief." |
| 1.2 | Same | Reverse, over Arjuna's shoulder | Arjuna's head lifts. | "How can I kill my own blood?" |
| 1.3 | Same | First choice: three answers on screen | Player picks duty, devotion or knowledge. | (choice text, no voice) |
| 1.4 | Sky and ground | Tilt from the sun down to the field | Krishna's answer matches the chosen path (three variants). | "The act is yours. The fruit is not." |
| 1.5 | Chariot side | Slow slide along the wheel and the reins | Second exchange. Hands on the reins, hands on the bow. | "Do your work, and do it well." |
| 1.6 | Same | Second choice | Player picks again. Focus stat nudges. | (choice text, no voice) |
| 1.7 | Between lines | Long lens down the gap between the armies | Dust turns gold. The armies wait. | "The field will not wait for you." |
| 1.8 | Arjuna close | Handheld-feel push in, close on his eyes | Third choice, the heaviest. | (choice text, no voice) |
| 1.9 | Wide | Rise up and back over the chariot | The Gita ends. Arjuna stands. | "I will fight." |
| 1.10 | Same | Hold, then cut on the conch | Krishna smiles and takes the reins. | "Then take up the bow, Arjuna." |
| 1.11 | Field | Cut to the bow being raised, low angle | The Gandiva comes up, string drawn. | (no line, music peak) |
| 1.12 | Chapter card | Static frame, 2 seconds | "Chapter 2: Bhishma's Fall" | (none) |

Assets needed: choice UI, three answer variants for 1.4, focus stat in save file, conch
sound, one music cue that builds to the conch.

---

## Chapter 2: Bhishma's Fall (grief and respect)

Goal: the first archery duel. Bhishma stands in the Kaurava line. He will not lift his
bow against Arjuna, so Shikhandi rides in front. The player must hit the gaps in his
armour while the wind pushes arrows.

| # | Place | Camera | What happens | Spoken line |
|---|---|---|---|---|
| 2.1 | Kaurava line | Ground level, long lens, Bhishma among his men | The old warrior stands still. Banners move behind him. | "He has taken a vow not to fight me." |
| 2.2 | Chariot | Over the shoulder, aiming view fades in | The bow rises. The wind indicator appears. | "Shikhandi will go before me." |
| 2.3 | Aim | Zoomed aim view, shallow | First shot: the armour eats it. | (no line, impact sound) |
| 2.4 | Aim | Same | Second and third shots: find gaps at the shoulder and the waist. | "Aim where the plate ends." |
| 2.5 | Bhishma | Slow push in on his face as arrows land | He does not fall. He looks at Arjuna. | "You have learned, my child." |
| 2.6 | Field | Wide, the whole line watching | The last arrow. He goes down onto the arrows. | "Forgive me, grandsire." |
| 2.7 | Bhishma, low | Very low angle under the arrow bed | The sky above him. Dust settles. | "I am not angry. Finish what you began." |
| 2.8 | Chapter end | Slow fade, chapter card | End of the milestone. | (none) |

Assets needed: Bhishma model (new), arrow-hit feedback, aim UI, wind indicator, arrow
bed prop for the final shot, one somber music cue.

---

## Production order

1. Krishna model (in build) then a Krishna-in-chariot pose set.
2. Chapter 0 as a camera-only cutscene using the existing world, so the look of the
   chariot, the armies and the dawn light is settled first.
3. Choice UI and the Gita text for chapter 1 (no voice needed for choices).
4. Bhishma model and the aim/duel loop for chapter 2.
5. Music and conch last, once the camera beats are locked.
