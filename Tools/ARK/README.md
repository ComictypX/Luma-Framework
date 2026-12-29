# ARK Survival Evolved · DX11 compatibility check

**Status** — Runtime support is unverified. This branch adds a local log reader and a test procedure. It keeps Luma's renderer unchanged. Target the Windows x64 Steam client for Survival Evolved (app 346110). The first question is whether the generic Unreal Engine module recognizes the game's temporal anti-aliasing (TAA) pass.

## Reproduce the baseline

Reference revision [78405c4](https://github.com/Filoppi/Luma-Framework/commit/78405c46ec4284362dccd22bf12d4e78287a30c7) corresponds to [build 917](https://github.com/Filoppi/Luma-Framework/releases/tag/latest-917). Record the actual build used for each run.

1. Choose a local single-player scene with fine foliage against the sky. Use the supported offline launch option without BattlEye. Keep the experiment away from protected multiplayer. Start at native resolution, 100% resolution scale and Epic anti-aliasing. Disable external upscaling, sharpening and frame generation for this comparison.
2. Run the scene without Luma. Record a stationary view, slow pan and sideways motion along the same route. Note foliage shimmer, ghosting, HUD legibility and frame times.
3. Close the game and back up any existing ReShade files outside the game folder. Follow the release instructions for `Luma-Unreal_Engine.zip` beside `ShooterGame.exe` in `ShooterGame\Binaries\Win64`. Keep track of added files for rollback. Use Home to check that both ReShade and Luma appear. Repeat the scene before trying any new effect.
4. Exit the game and inspect that session's ReShade.log before another launch replaces it. Run the following from the repository root with Python 3.9+ (standard library only). Replace the sample path.

```powershell
py -3 Tools/ARK/inspect_taa.py "C:\path\to\ShooterGame\Binaries\Win64\ReShade.log"
```

The script reads a single session, prints selected values as JSON and leaves the log untouched. Keep logs, screenshots with identifying data, game files and shader dumps out of the public repository. To revert, close the game, remove only the files added for this test and restore the backups.

## Interpret the evidence

| Result | Next check |
| --- | --- |
| `no_detection_marker` | Verify session, add-on loading, log verbosity and in-game AA. This result alone cannot establish that TAA is absent. |
| `candidate_only` | Inspect the candidate and resource checks in the UE module. A shader signature alone is inconclusive. |
| `taa_detected` | Luma reported a match. If FSR is available, compare native AA at 1:1 with the baseline. Verify the scene renders, inspect moving foliage, check the HUD and measure frame times. |

Record the game build, Luma revision, GPU, resolution, AA setting, detection result and frame times with the visual observations. TAA detection does not establish FSR compatibility. If the scene goes black or becomes unstable, restore the baseline before further tests.

## Next development task for Codex

Stay on `feature/ark-survival-evolved`. Start from the generic [Unreal Engine module](../../Source/Games/Unreal%20Engine/main.cpp) and [shader detection](../../Source/Games/Unreal%20Engine/includes/shader_detect.hpp). At the reference revision the candidate is logged near line 1518. The subsequent check around lines 2240–2317 looks for at least two color resources, one depth resource and one velocity resource.

- If evidence stops at a candidate, add opt-in, rate-limited diagnostic output for the rejected resource counts and formats in a development build. Keep default logging and detection thresholds unchanged. Check whether a game-specific adjustment is actually required.
- If the pass is recognized, verify actual FSR output before changing detection. Keep renderer changes isolated to the tested case with a clean fallback to the original pass.
- Follow the upstream [build instructions](../../ReadMe.md) for a Windows x64 `Development-Release` build of the Unreal Engine project. Compare both the test build and `Publishing-Release` before proposing an upstream change. Report untested configurations explicitly.

Run the parser checks from the repository root with `python -B -m unittest discover -s Tools/ARK -v`. The tests use synthetic messages and require neither a game installation nor a GPU.
