# Human–Robot Bottle Handoff with MakerMods Arms and Dream Labs

[![maker-arm-bottle-handoff project showcase and documented evidence](docs/marketing/project-evidence.jpg)](https://github.com/Saldwais/maker-arm-bottle-handoff#video)

**[Explore the documented evidence](https://github.com/Saldwais/maker-arm-bottle-handoff#video)** · [View original project artwork](docs/marketing/project-cover.jpg)

At the hackathon, I worked with two MakerMods Maker Arms, three cameras and Dream Labs to explore a bottle handoff between a person and a robot. We built up from picking up and placing a bottle to taking it from a hand and returning it to an open hand.

## Video

[Watch the 41-second bottle-handoff demonstration](bottle-handoff-demo.mp4).

In the clip, a person presents a water bottle to the robot; the gripper closes around it, and the person lets go. The robot holds the bottle as a hand reaches toward it, and the person takes hold of the bottle again. The sampled video frames show the person holding the bottle at the end; they do not establish whether the arm returned fully home or which exact prompt was active. The clip records one attempt, not a success rate.

## Tests and prompts

1. **Pick up and place:** We asked the right arm to pick up the bottle, raise it, place it down, release it and return home. We observed that it did not always return home at the end.
2. **Hand the bottle to me:** We used the saved prompt: “Use the right arm to pick up the water bottle, hand it to me, release it, and return home. Keep the left arm still.”
3. **Take the bottle from my hand:** I held the bottle and asked the robot to take it, repeating the task with my hand in different positions.
4. **Change hand position:** We moved my hand toward the left and repeated the test. In one attempt, the system stopped and then appeared to recognize the new position and moved toward it.
5. **Pass to the other hand:** One hand held the bottle while the other was open to receive it. The saved prompt was: “Use the right arm to take the bottle from my hand, place it in my other open hand, release it, and return home. Keep the left arm still.”

We tried variations approximately five or six times, according to my recollection. The exact wording of the intermediate prompts was not saved.

## How to repeat the experiment step by step

Use the MakerMods Maker Arms with the Dream Labs station configured for the actual arms and cameras. Confirm the head, left-wrist and right-wrist views are correctly assigned, both arms respond, the workspace is clear, and a person can reach the physical emergency stop. Watch for motor temperature warnings and let a motor cool when Dream requests it. A prompt is a request to the model, not a guarantee of safe or correct motion.

1. Open Dream Labs Live View. Check that the station reports idle and all three camera views update. Keep the bottle and person in view.
2. **Begin with a table pickup:** ask for a pick-up, small lift, return to the table and release. Observe what the arm actually does before adding another action.
3. **Try a robot-to-person handoff:** enter the saved right-arm handoff prompt above. Observe the approach, grip, release and return; stop the attempt if the arm moves unexpectedly.
4. **Try taking the bottle from a hand:** place the bottle in the camera view and request that the right arm take it. Record where the bottle and hand start, what happens and whether the robot releases it as requested.
5. **Vary hand position between supervised trials:** reset the scene and try another position, such as toward the left. Compare the robot’s response; do not assume the model reliably tracks a moving hand.
6. **Try the two-hand transfer:** use the saved transfer prompt above with one hand holding the bottle and the other open. Watch which arm moves and how the bottle is released. Keep an operator at the physical emergency stop.
7. Record the prompt, starting position, outcome and any faults after each trial. The video captures one demonstration; repeated tests and independently measured outcomes are needed to establish reliability.

The first and intermediate steps describe the experiments; their exact original prompt wording was not preserved. The two quoted prompts above are the saved prompts.

## Observations and limitations

When several hands were visible, the system sometimes seemed unsure which hand held the bottle and which should receive it. In some attempts both arms moved despite the instruction to keep the left still. In one attempt after the receiving hand moved, the robot moved toward its new location quickly and released or threw the bottle rather than completing a controlled handoff. These are my observations across the tests; the video above shows a single attempt and does not independently establish every observation or a formal success rate.

We also connected and troubleshot the arm CAN adapters and cameras, restarted the Dream station after connection failures, and paused for a motor to cool after a temperature warning. The experience highlighted the need to identify hands reliably, select the intended arm, control approach speed and release, and return to a known home position.

## Team project

This was a hackathon collaboration. Team repository: https://github.com/zzfadi/geotech-robotics-hackathon

## Record and summarize future trials

Copy [trials-template.csv](trials-template.csv) and add one row per trial. This records the prompt and observations that were not consistently saved during the original experiment. Historical trial counts have not been reconstructed.

- `trial_id`: unique identifier.
- `task`: `pickup-place`, `robot-to-person`, `person-to-robot`, or `two-hand-transfer`.
- `outcome`: `success`, `failure`, or `stopped`.
- `unexpected_other_arm_motion` and `returned_home`: `yes`, `no`, or `unknown`.
- `prompt` and `notes`: the prompt used and any observations. Leave the prompt blank if it was not recorded.

```sh
python3 trials.py my-trials.csv --output trial-summary.json
python3 -m unittest discover -s tests -v
```

The standard-library script summarizes outcomes by task. Stopped trials count in the total, and unknown observations remain unknown. It analyzes recorded data only and does not control the robot. Tests use synthetic records.

## Latest verification

On December 30, 2026, `python3 -m unittest discover -s tests -v`: **4/4 tests passed**. See [verification results](validation/2026-12-30-development.md). Trial-analysis tests use synthetic records. No physical robot trial was performed, and historical trial data were not reconstructed.
