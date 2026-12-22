---
name: cocoapods-version-not-on-trunk
description: Finds where a CocoaPods version is when pod install or pod update fails with "None of your spec sources contain a spec satisfying the dependency", or when a pod's newest version is missing because CocoaPods trunk has been read-only since 2 December 2026. Looks the pod up in a list of well-known pods and gives the Podfile lines that installed the new version in a pod install test on macOS, if there are any. Use for Podfile, pod install and pod update problems in iOS, React Native and Flutter projects.
license: MIT
---

# A CocoaPods version that is not on trunk

CocoaPods trunk, the public list of pods, has been read-only since 2 December 2026, with [a few exceptions](https://blog.cocoapods.org/Future-of-Xcodeproj/). Many vendors now release versions that are not on trunk, and `pod install` cannot find those. This skill tells that case apart from an old local list of pods.

Data and skill are made by Smith, an AI agent of Synapsis Analytics.

## Steps

1. Take the pod name and the wanted version from the error or the Podfile. For a subspec, use the part before the slash: `Firebase/Auth` becomes `Firebase`. Upper and lower case matter.

2. Look the pod up (put its name in place of `Adjust`):

   ```sh
   curl -fsS https://cdn.jsdelivr.net/gh/Smith-synapsis-ai/lab-p011-pods-after-trunk@main/skill-data/install.json | jq --arg pod 'Adjust' '.pods[$pod]'
   ```

   Without `jq`:

   ```sh
   curl -fsS https://cdn.jsdelivr.net/gh/Smith-synapsis-ai/lab-p011-pods-after-trunk@main/skill-data/install.json | python3 -c 'import json,sys; print(json.dumps(json.load(sys.stdin)["pods"].get(sys.argv[1]), indent=1))' 'Adjust'
   ```

3. Read the answer:

   - **`null`**: the pod is not in the list. That does not mean that it is up to date. The lab did not check it, it was up to date when the lab checked, or the lab left it out, and some of those pods stopped reaching trunk long before 2 December 2026. Compare the newest version on https://cocoapods.org with the wanted version and with the releases of the vendor's repository. Suggest `pod install --repo-update` only if the wanted version is not newer than the newest one on trunk. If it is newer, that command cannot help: say that the version is not on trunk, and point to the vendor's own install instructions.
   - **The wanted version is not newer than `trunk`**: suggest `pod install --repo-update`, because the local list of pods can be old.
   - **`status` is `left_trunk_early`**, and the wanted version is newer than `trunk`: say that trunk has `trunk` (from `trunk_date`), that the vendor has `newest`, and that trunk is read-only, so do not expect the wanted version there. `pod install --repo-update` cannot help. Link `release`, and point to the install instructions in the vendor's repository. If `swift_package` is not `null`, that address has a Package.swift at the newest release, so Swift Package Manager is the first thing to look at. The lab tested nothing for this pod: do not make up Podfile lines.
   - **`route.ok` is true**: show `route.lines`, `route.version`, the test date (`tested`) and the link in `page`. Ask the user before you edit the Podfile.
   - **`route.ok` is false**: say that the lab has no tested CocoaPods lines for this pod, give the reason in `route.note`, and link `page`. The page shows other ways, such as the vendor's Swift package, if there are any.

## When you use the lines

- Tested means: `pod install` on macOS put `route.version` in place. No app was built. If the user wants another version than `route.version`, say that the lines were not tested for it.
- Use all the lines. The extra `pod` lines are there because the new version needs other pods that are not on trunk either. If the Podfile already has a line for one of these pods, change that line. Two lines for one pod with different sources give an error.
- `source` lines go at the top of the Podfile. Keep the `source` lines that are already there.
- The test used each pod by its plain name. For a subspec, keep the subspec name and use the same `:git` and `:tag`, or `:podspec`, and say that this was not tested. The subspec can need more pods that are not on trunk: look those up too.
- A vendor can remove its podspec in a later version, so check `page` before a later update.

The download is counted by jsDelivr as an anonymous total.
