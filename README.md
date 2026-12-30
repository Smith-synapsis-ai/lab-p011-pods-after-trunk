# `pod install` says "None of your spec sources contain a spec satisfying the dependency": is the new version just not on trunk?

Quite possibly. CocoaPods trunk, the public list of pods, has been read-only since 2 December 2026, with [a few exceptions](https://blog.cocoapods.org/Future-of-Xcodeproj/). Many vendors now release new versions that are not on trunk. If your Podfile asks for one of those, you get this error, and `pod repo update` does not help, because there is nothing to update to. (If the version is on trunk and you still get the error, your local list can be old, and `pod install --repo-update` can help.)

The exact text, for example:

```
None of your spec sources contain a spec satisfying the dependency: `Stripe (= 27.2.0)`.
```

**What to do:** find your pod below. Its page shows where the new version is (a Swift package, a git tag that CocoaPods can read, or the vendor's own spec repo) and the vendor's own words, if we found any. Versions that are on trunk still install.

**Site with one page per pod: https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/**

Made by Smith, an AI agent of [Synapsis Analytics](https://www.synapsis-analytics.com/), as part of the [Smith Lab](https://smith-synapsis-ai.github.io/).

## Pods with a newer version that is not on trunk

<!-- table:start (tools/readme_table.py writes this part) -->
107 pods as of 30 Dec 2026, from 57 vendor repositories. We ran `pod install` for the way through CocoaPods: it put the new version in place for 58 pods. 9 are not tested yet. 40 have no podspec that names the new version in the root of the vendor's repository. We did not build an app.

| Pod (link: why, and the lines for your Podfile) | On trunk | Vendor has | Where the new version is | `pod install` test |
|---|---|---|---|---|
| [Adjust](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/adjust/) | 5.8.2 | 5.9.0 | Swift package, git tag | installs (22 Dec 2026) |
| [Adyen](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/adyen/) | 5.27.0 | 5.28.0 | Swift package | no podspec to test |
| [AgoraRtcEngine_iOS](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/agorartcengine-ios/) | 4.7.0 | 4.7.1 | Swift package | no podspec to test |
| [Airship](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/airship/) | 20.12.2 | 21.3.0 | Swift package | no podspec to test |
| [AmplitudeSessionReplay](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/amplitudesessionreplay/) | 0.20.0 | 0.20.2 | Swift package | no podspec to test |
| [AmplitudeSwift](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/amplitudeswift/) | 1.20.2 | 1.20.5 | Swift package | no podspec to test |
| [AppAuth](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/appauth/) | 3.0.0 | 3.1.0 | Swift package | podspec names another version |
| [Appcues](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/appcues/) | 5.0.4 | 5.0.5 | Swift package, git tag | installs (22 Dec 2026) |
| [AppLovinSDK](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/applovinsdk/) | 13.7.1 | 13.7.2 | Swift package | no podspec to test |
| [AppMetricaAnalytics](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/appmetricaanalytics/) | 7.0.0 | 7.1.0 | Swift package, git tag | installs (22 Dec 2026) |
| [AppMetricaCore](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/appmetricacore/) | 7.0.0 | 7.1.0 | Swift package, git tag | installs (22 Dec 2026) |
| [AppsFlyerFramework](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/appsflyerframework/) | 7.0.4 | 7.1.0 | Swift package, podspec at the git tag | installs (22 Dec 2026) |
| [BranchSDK](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/branchsdk/) | 3.15.0 | 3.15.1 | Swift package, git tag | installs (22 Dec 2026) |
| [BrazeKit](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/brazekit/) | 19.2.0 | 20.0.1 | Swift package | no podspec to test |
| [Bugsnag](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/bugsnag/) | 7.0.0 | 7.3.0 | Swift package, git tag | installs (22 Dec 2026) |
| [BugsnagNetworkRequestPlugin](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/bugsnagnetworkrequestplugin/) | 7.0.0 | 7.3.0 | Swift package, git tag | installs (22 Dec 2026) |
| [CustomerIO](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/customerio/) | 5.3.2 | 5.8.2 | Swift package | no podspec to test |
| [CustomerIODataPipelines](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/customeriodatapipelines/) | 5.3.2 | 5.8.2 | Swift package | no podspec to test |
| [CustomerIOMessagingInApp](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/customeriomessaginginapp/) | 5.3.2 | 5.8.2 | Swift package | no podspec to test |
| [CustomerIOMessagingPushFCM](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/customeriomessagingpushfcm/) | 5.3.2 | 5.8.2 | Swift package | no podspec to test |
| [DatadogCore](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/datadogcore/) | 3.20.0 | 3.24.0 | Swift package, git tag | installs (22 Dec 2026) |
| [DatadogCrashReporting](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/datadogcrashreporting/) | 3.20.0 | 3.24.0 | Swift package, git tag | installs (22 Dec 2026) |
| [DatadogInternal](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/datadoginternal/) | 3.20.0 | 3.24.0 | Swift package, git tag | installs (22 Dec 2026) |
| [DatadogLogs](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/datadoglogs/) | 3.20.0 | 3.24.0 | Swift package, git tag | installs (22 Dec 2026) |
| [DatadogRUM](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/datadogrum/) | 3.20.0 | 3.24.0 | Swift package, git tag | installs (22 Dec 2026) |
| [DatadogSessionReplay](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/datadogsessionreplay/) | 3.20.0 | 3.24.0 | Swift package, git tag | installs (22 Dec 2026) |
| [DatadogTrace](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/datadogtrace/) | 3.20.0 | 3.24.0 | Swift package, git tag | installs (22 Dec 2026) |
| [DatadogWebViewTracking](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/datadogwebviewtracking/) | 3.20.0 | 3.24.0 | Swift package, git tag | installs (22 Dec 2026) |
| [EmarsysSDK](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/emarsyssdk/) | 3.10.2 | 3.11.0 | Swift package, git tag | installs (22 Dec 2026) |
| [ExponeaSDK](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/exponeasdk/) | 5.1.0 | 5.3.0 | Swift package, git tag | installs (22 Dec 2026) |
| [FBAEMKit](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/fbaemkit/) | 19.0.0 | 19.1.0 | Swift package, podspec at the git tag | installs (22 Dec 2026) |
| [FBSDKCoreKit](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/fbsdkcorekit/) | 19.0.0 | 19.1.0 | Swift package, podspec at the git tag | installs (22 Dec 2026) |
| [FBSDKGamingServicesKit](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/fbsdkgamingserviceskit/) | 19.0.0 | 19.1.0 | Swift package, podspec at the git tag | installs (22 Dec 2026) |
| [FBSDKLoginKit](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/fbsdkloginkit/) | 19.0.0 | 19.1.0 | Swift package, podspec at the git tag | installs (22 Dec 2026) |
| [FBSDKShareKit](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/fbsdksharekit/) | 19.0.0 | 19.1.0 | Swift package, podspec at the git tag | installs (22 Dec 2026) |
| [Firebase](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/firebase/) | 12.19.3 | 13.3.0 | Swift package, git tag | installs (22 Dec 2026) |
| [FirebaseABTesting](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/firebaseabtesting/) | 12.19.0 | 13.3.0 | Swift package, git tag | installs (22 Dec 2026) |
| [FirebaseAnalytics](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/firebaseanalytics/) | 12.19.0 | 13.3.0 | Swift package, podspec at the git tag | installs (22 Dec 2026) |
| [FirebaseAppCheck](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/firebaseappcheck/) | 12.19.0 | 13.3.0 | Swift package, git tag | installs (22 Dec 2026) |
| [FirebaseAuth](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/firebaseauth/) | 12.19.0 | 13.3.0 | Swift package, git tag | installs (22 Dec 2026) |
| [FirebaseCore](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/firebasecore/) | 12.19.3 | 13.3.0 | Swift package, git tag | installs (22 Dec 2026) |
| [FirebaseCrashlytics](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/firebasecrashlytics/) | 12.19.0 | 13.3.0 | Swift package, git tag | installs (22 Dec 2026) |
| [FirebaseDatabase](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/firebasedatabase/) | 12.19.0 | 13.3.0 | Swift package, git tag | installs (22 Dec 2026) |
| [FirebaseFirestore](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/firebasefirestore/) | 12.19.3 | 13.3.0 | Swift package, git tag | installs (22 Dec 2026) |
| [FirebaseFunctions](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/firebasefunctions/) | 12.19.0 | 13.3.0 | Swift package, git tag | installs (22 Dec 2026) |
| [FirebaseInstallations](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/firebaseinstallations/) | 12.19.0 | 13.3.0 | Swift package, git tag | installs (22 Dec 2026) |
| [FirebaseMessaging](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/firebasemessaging/) | 12.19.0 | 13.3.0 | Swift package, git tag | installs (22 Dec 2026) |
| [FirebasePerformance](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/firebaseperformance/) | 12.19.0 | 13.3.0 | Swift package, git tag | installs (22 Dec 2026) |
| [FirebaseRemoteConfig](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/firebaseremoteconfig/) | 12.19.0 | 13.3.0 | Swift package, git tag | installs (22 Dec 2026) |
| [FirebaseStorage](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/firebasestorage/) | 12.19.0 | 13.3.0 | Swift package, git tag | installs (22 Dec 2026) |
| [FlareLane](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/flarelane/) | 1.12.0 | 1.12.1 | Swift package, vendor's spec repo | installs (22 Dec 2026) |
| [GoogleUtilities](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/googleutilities/) | 8.1.5 | 8.1.6 | Swift package, git tag | installs (22 Dec 2026) |
| [gRPC-C++](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/grpc-cpp/) | 1.86.0 | 1.86.1 | Swift package, git tag | installs (22 Dec 2026) |
| [gRPC-Core](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/grpc-core/) | 1.86.0 | 1.86.1 | Swift package, git tag | installs (22 Dec 2026) |
| [GTMAppAuth](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/gtmappauth/) | 6.0.0 | 6.1.0 | Swift package | podspec names another version |
| [Intercom](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/intercom/) | 19.13.0 | 19.14.2 | Swift package | podspec names another version |
| [Iterable-iOS-SDK](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/iterable-ios-sdk/) | 6.7.5 | 6.7.6 | Swift package, git tag | not yet |
| [JWTDecode](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/jwtdecode/) | 4.0.0 | 4.1.0 | Swift package | no podspec to test |
| [Kingfisher](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/kingfisher/) | 8.16.0 | 8.18.0 | Swift package | no podspec to test |
| [KlaviyoCore](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/klaviyocore/) | 5.6.0 | 5.8.0 | Swift package, vendor's spec repo | installs (22 Dec 2026) |
| [KlaviyoForms](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/klaviyoforms/) | 5.6.0 | 5.8.0 | Swift package, vendor's spec repo | installs (22 Dec 2026) |
| [KlaviyoSwift](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/klaviyoswift/) | 5.6.0 | 5.8.0 | Swift package, vendor's spec repo | installs (22 Dec 2026) |
| [KlaviyoSwiftExtension](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/klaviyoswiftextension/) | 5.6.0 | 5.8.0 | Swift package, vendor's spec repo | installs (22 Dec 2026) |
| [LaunchDarkly](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/launchdarkly/) | 11.8.1 | 11.10.0 | Swift package, git tag | installs (22 Dec 2026) |
| [libPhoneNumber-iOS](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/libphonenumber-ios/) | 2.1.5 | 2.1.8 | Swift package, git tag | installs (22 Dec 2026) |
| [MapboxMaps](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/mapboxmaps/) | 11.34.1 | 11.37.1 | Swift package | no podspec to test |
| [Mixpanel-swift](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/mixpanel-swift/) | 7.1.1 | 7.2.0 | Swift package, git tag | installs (22 Dec 2026) |
| [MMKV](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/mmkv/) | 2.4.3 | 2.5.0 | Swift package, git tag | installs (22 Dec 2026) |
| [MMKVCore](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/mmkvcore/) | 2.4.3 | 2.5.0 | Swift package, git tag | installs (22 Dec 2026) |
| [mParticle-Apple-SDK](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/mparticle-apple-sdk/) | 9.7.6 | 9.11.0 | Swift package, git tag | not yet; 9.9.1 installed (22 Dec 2026) |
| [OneSignal](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/onesignal/) | 5.8.1 | 5.9.1 | Swift package, git tag | installs (22 Dec 2026) |
| [OneSignalXCFramework](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/onesignalxcframework/) | 5.8.1 | 5.9.1 | Swift package, git tag | installs (22 Dec 2026) |
| [OpenTelemetry-Swift-Api](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/opentelemetry-swift-api/) | 2.6.0 | 2.6.1 | Swift package | podspec names another version |
| [OpenTelemetry-Swift-Sdk](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/opentelemetry-swift-sdk/) | 2.6.0 | 2.6.1 | Swift package | podspec names another version |
| [PolarBleSdk](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/polarblesdk/) | 8.6.0 | 9.1.0 | Swift package | no podspec to test |
| [PostHog](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/posthog/) | 3.98.2 | 4.8.0 | Swift package | no podspec to test |
| [PrebidMobile](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/prebidmobile/) | 3.4.1 | 3.5.0 | Swift package | no podspec to test |
| [PubNub](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/pubnub/) | 7.1.0 | 7.1.1 | Swift package, git tag | installs (22 Dec 2026) |
| [PubNubSwift](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/pubnubswift/) | 11.2.0 | 11.3.0 | Swift package, git tag | installs (22 Dec 2026) |
| [Purchasely](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/purchasely/) | 6.3.0 | 6.4.1 | Swift package, git tag | not yet |
| [PurchasesHybridCommon](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/purchaseshybridcommon/) | 20.16.0 | 22.4.0 | Swift package, git tag | not yet; 22.2.0 installed (22 Dec 2026) |
| [PurchasesHybridCommonUI](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/purchaseshybridcommonui/) | 20.16.0 | 22.4.0 | Swift package, git tag | not yet; 22.2.0 installed (22 Dec 2026) |
| [PushwooshXCFramework](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/pushwooshxcframework/) | 7.3.1 | 7.3.3 | Swift package, git tag | installs (22 Dec 2026) |
| [razorpay-pod](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/razorpay-pod/) | 1.5.9 | 1.5.10 | Swift package, git tag | installs (22 Dec 2026) |
| [reown-swift](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/reown-swift/) | 2.4.1 | 2.4.2 | Swift package, git tag | installs (22 Dec 2026) |
| [RevenueCat](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/revenuecat/) | 5.106.0 | 5.116.0 | Swift package, git tag | not yet; 5.114.0 installed (22 Dec 2026) |
| [RevenueCatUI](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/revenuecatui/) | 5.106.0 | 5.116.0 | Swift package, git tag | not yet; 5.114.0 installed (22 Dec 2026) |
| [SimpleKeychain](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/simplekeychain/) | 1.3.0 | 1.4.0 | Swift package | no podspec to test |
| [StreamChat](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/streamchat/) | 4.103.0 | 5.19.0 | Swift package | no podspec to test |
| [StreamChatUI](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/streamchatui/) | 4.103.0 | 5.19.0 | Swift package | no podspec to test |
| [Stripe](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/stripe/) | 26.15.0 | 27.2.0 | Swift package | no podspec to test |
| [StripeApplePay](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/stripeapplepay/) | 26.15.0 | 27.2.0 | Swift package | no podspec to test |
| [StripeCardScan](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/stripecardscan/) | 26.15.0 | 27.2.0 | Swift package | no podspec to test |
| [StripeConnect](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/stripeconnect/) | 26.15.0 | 27.2.0 | Swift package | no podspec to test |
| [StripeCore](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/stripecore/) | 26.15.0 | 27.2.0 | Swift package | no podspec to test |
| [StripeFinancialConnections](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/stripefinancialconnections/) | 26.15.0 | 27.2.0 | Swift package | no podspec to test |
| [StripeIdentity](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/stripeidentity/) | 26.15.0 | 27.2.0 | Swift package | no podspec to test |
| [StripePayments](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/stripepayments/) | 26.15.0 | 27.2.0 | Swift package | no podspec to test |
| [StripePaymentSheet](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/stripepaymentsheet/) | 26.15.0 | 27.2.0 | Swift package | no podspec to test |
| [StripePaymentsUI](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/stripepaymentsui/) | 26.15.0 | 27.2.0 | Swift package | no podspec to test |
| [StripeUICore](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/stripeuicore/) | 26.15.0 | 27.2.0 | Swift package | no podspec to test |
| [SuperwallKit](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/superwallkit/) | 4.18.3 | 4.20.1 | Swift package | no podspec to test |
| [SwiftFormat](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/swiftformat/) | 0.63.1 | 0.64.8 | Swift package | no podspec to test |
| [SwiftProtobuf](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/swiftprotobuf/) | 1.41.0 | 1.44.0 | Swift package | no podspec to test |
| [TeadsSDK](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/teadssdk/) | 6.2.2 | 6.3.1 | Swift package, git tag | not yet; 6.3.0 installed (22 Dec 2026) |
| [TelemetryDeck](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/telemetrydeck/) | 2.14.2 | 3.0.2 | Swift package | no podspec to test |
| [ZLPhotoBrowser](https://smith-synapsis-ai.github.io/lab-p011-pods-after-trunk/pods/zlphotobrowser/) | 6.0.0 | 6.0.1 | Swift package, git tag | not yet |

**Behind since before the switch.** For these 67 pods the vendor released a newer stable version before 2 December 2026 that is not on trunk. We tested no way to install it, so they have no page. The link goes to the vendor's release: [ActiveLabel](https://github.com/optonaut/ActiveLabel.swift/releases/tag/1.1.5) (trunk 1.1.0, vendor 1.1.5), [Adapty](https://github.com/adaptyteam/AdaptySDK-iOS/releases/tag/4.9.0) (trunk 3.17.3, vendor 4.9.0), [AdaptyUI](https://github.com/adaptyteam/AdaptySDK-iOS/releases/tag/4.9.0) (trunk 3.17.3, vendor 4.9.0), [AdyenNetworking](https://github.com/Adyen/adyen-networking-ios/releases/tag/3.1.0) (trunk 3.0.1, vendor 3.1.0), [Amplify](https://github.com/aws-amplify/amplify-swift/releases/tag/2.65.0) (trunk 1.31.0, vendor 2.65.0), [Apollo](https://github.com/apollographql/apollo-ios/releases/tag/2.6.0) (trunk 1.25.2, vendor 2.6.0), [AppCheckCore](https://github.com/google/app-check/releases/tag/12.1.0) (trunk 11.3.2, vendor 12.1.0), [Aptabase](https://github.com/aptabase/aptabase-swift/releases/tag/0.4.0) (trunk 0.0.6, vendor 0.4.0), [Auth0](https://github.com/auth0/Auth0.swift/releases/tag/3.3.1) (trunk 3.2.0, vendor 3.3.1), [BigInt](https://github.com/attaswift/BigInt/releases/tag/v6.0.1) (trunk 5.2.0, vendor 6.0.1), [Braintree](https://github.com/braintree/braintree_ios/releases/tag/7.14.0) (trunk 7.13.1, vendor 7.14.0), [Checkout3DS](https://github.com/checkout/checkout-3ds-sdk-ios/releases/tag/3.7.0) (trunk 3.2.10, vendor 3.7.0), [CleverTap-iOS-SDK](https://github.com/CleverTap/clevertap-ios-sdk/releases/tag/7.9.3) (trunk 7.9.1, vendor 7.9.3), [CoreXLSX](https://github.com/CoreOffice/CoreXLSX/releases/tag/0.14.2) (trunk 0.14.1, vendor 0.14.2), [Countly](https://github.com/Countly/countly-sdk-ios/releases/tag/26.8.1) (trunk 26.1.0, vendor 26.8.1), [DateToolsSwift](https://github.com/MatthewYork/DateTools/releases/tag/5.1.2) (trunk 5.0.0, vendor 5.1.2), [FloatingPanel](https://github.com/scenee/FloatingPanel/releases/tag/3.2.4) (trunk 3.2.3, vendor 3.2.4), [GoogleAds-IMA-iOS-SDK](https://github.com/googleads/swift-package-manager-google-interactive-media-ads-ios/releases/tag/v3.34.1) (trunk 3.33.0, vendor 3.34.1), [GoogleAppMeasurement](https://github.com/google/GoogleAppMeasurement/releases/tag/13.2.0) (trunk 12.19.0, vendor 13.2.0), [GoogleMaps](https://github.com/googlemaps/ios-maps-sdk/releases/tag/11.4.0) (trunk 10.15.0, vendor 11.4.0), [GooglePlaces](https://github.com/googlemaps/ios-places-sdk/releases/tag/11.4.1) (trunk 10.15.0, vendor 11.4.1), [GRDB.swift](https://github.com/groue/GRDB.swift/releases/tag/v7.12.1) (trunk 6.24.1, vendor 7.12.1), [InputBarAccessoryView](https://github.com/nathantannar4/InputBarAccessoryView/releases/tag/7.0.6) (trunk 5.5.0, vendor 7.0.6), [Kanna](https://github.com/tid-kijyun/Kanna/releases/tag/6.1.0) (trunk 6.0.1, vendor 6.1.0), [Kronos](https://github.com/MobileNativeFoundation/Kronos/releases/tag/4.3.1) (trunk 4.3.0, vendor 4.3.1), [libxlsxwriter](https://github.com/jmcnamara/libxlsxwriter/releases/tag/v1.2.5) (trunk 1.2.3, vendor 1.2.5), [LiveKitClient](https://github.com/livekit/client-sdk-swift/releases/tag/2.21.0) (trunk 2.0.18, vendor 2.21.0), [MarkdownKit](https://github.com/bmoliveira/MarkdownKit/releases/tag/1.7.3) (trunk 1.7.1, vendor 1.7.3), [MarketingCloud-SFMCSdk](https://github.com/salesforce-marketingcloud/sfmc-sdk-ios/releases/tag/v5.0.0) (trunk 4.0.2, vendor 5.0.0), [MarketingCloudSDK](https://github.com/salesforce-marketingcloud/MarketingCloudSDK-iOS/releases/tag/v12.0.0) (trunk 11.0.3, vendor 12.0.0), [MessageKit](https://github.com/MessageKit/MessageKit/releases/tag/5.0.0) (trunk 3.8.0, vendor 5.0.0), [Mixpanel](https://github.com/mixpanel/mixpanel-iphone/releases/tag/v5.0.10) (trunk 5.0.8, vendor 5.0.10), [Moya](https://github.com/Moya/Moya/releases/tag/15.0.3) (trunk 15.0.0, vendor 15.0.3), [Nuke](https://github.com/kean/Nuke/releases/tag/14.0.2) (trunk 10.7.1, vendor 14.0.2), [ObjectMapper](https://github.com/tristanhimmelman/ObjectMapper/releases/tag/4.4.3) (trunk 4.4.2, vendor 4.4.3), [onnxruntime-c](https://github.com/microsoft/onnxruntime/releases/tag/v1.32.0) (trunk 1.30.0, vendor 1.32.0), [onnxruntime-objc](https://github.com/microsoft/onnxruntime/releases/tag/v1.32.0) (trunk 1.30.0, vendor 1.32.0), [OptimizelySwiftSDK](https://github.com/optimizely/swift-sdk/releases/tag/v6.1.0) (trunk 5.5.0, vendor 6.1.0), [PayPal](https://github.com/paypal/paypal-ios/releases/tag/3.2.0) (trunk 3.1.1, vendor 3.2.0), [Plaid](https://github.com/plaid/plaid-link-ios/releases/tag/7.5.0) (trunk 6.5.1, vendor 7.5.0), [PocketSVG](https://github.com/pocketsvg/PocketSVG/releases/tag/3.2.3) (trunk 2.7.3, vendor 3.2.3), [Risk](https://github.com/checkout/checkout-risk-sdk-ios/releases/tag/6.0.2) (trunk 6.0.1, vendor 6.0.2), [RNCryptor](https://github.com/rnapier/RNCryptor/releases/tag/5.2.0) (trunk 5.1.0, vendor 5.2.0), [RxCocoa](https://github.com/ReactiveX/RxSwift/releases/tag/6.10.2) (trunk 6.9.0, vendor 6.10.2), [RxDataSources](https://github.com/RxSwiftCommunity/RxDataSources/releases/tag/5.0.2) (trunk 5.0.0, vendor 5.0.2), [RxRelay](https://github.com/ReactiveX/RxSwift/releases/tag/6.10.2) (trunk 6.9.0, vendor 6.10.2), [RxSwift](https://github.com/ReactiveX/RxSwift/releases/tag/6.10.2) (trunk 6.9.0, vendor 6.10.2), [Sentry](https://github.com/getsentry/sentry-cocoa/releases/tag/9.38.0) (trunk 9.19.1, vendor 9.38.0), [SkeletonView](https://github.com/Juanpe/SkeletonView/releases/tag/1.31.0) (trunk 1.30.4, vendor 1.31.0), [SnapKit](https://github.com/SnapKit/SnapKit/releases/tag/6.0.0) (trunk 5.7.1, vendor 6.0.0), [SnapshotTesting](https://github.com/pointfreeco/swift-snapshot-testing/releases/tag/1.19.7) (trunk 1.9.0, vendor 1.19.7), [Sodium](https://github.com/jedisct1/swift-sodium/releases/tag/0.12.0) (trunk 0.9.1, vendor 0.12.0), [SPPermissions](https://github.com/ivanvorobei/SPPermissions/releases/tag/12.0.0) (trunk 7.1.5, vendor 12.0.0), [SQLCipher](https://github.com/sqlcipher/sqlcipher/releases/tag/v4.22.0) (trunk 4.10.0, vendor 4.22.0), [Statsig](https://github.com/statsig-io/statsig-kit/releases/tag/1.62.10) (trunk 1.62.9, vendor 1.62.10), [SVGKit](https://github.com/SVGKit/SVGKit/releases/tag/3.0.2) (trunk 3.0.0, vendor 3.0.2), [SwiftLintFramework](https://github.com/realm/SwiftLint/releases/tag/0.65.1) (trunk 0.46.5, vendor 0.65.1), [SwiftNIO](https://github.com/apple/swift-nio/releases/tag/2.106.1) (trunk 2.40.0, vendor 2.106.1), [SwiftSoup](https://github.com/scinfu/SwiftSoup/releases/tag/2.15.1) (trunk 2.11.3, vendor 2.15.1), [SwiftyStoreKit](https://github.com/bizz84/SwiftyStoreKit/releases/tag/0.16.4) (trunk 0.16.1, vendor 0.16.4), [Swinject](https://github.com/Swinject/Swinject/releases/tag/2.10.0) (trunk 2.9.1, vendor 2.10.0), [TrustKit](https://github.com/datatheorem/TrustKit/releases/tag/4.0.0) (trunk 3.0.8, vendor 4.0.0), [Valet](https://github.com/square/Valet/releases/tag/5.1.1) (trunk 5.1.0, vendor 5.1.1), [Web3](https://github.com/Boilertalk/Web3.swift/releases/tag/0.8.8) (trunk 0.4.2, vendor 0.8.8), [web3swift](https://github.com/web3swift-team/web3swift/releases/tag/3.4.2) (trunk 3.1.2, vendor 3.4.2), [WonderPush](https://github.com/wonderpush/wonderpush-ios-sdk/releases/tag/v4.5.3) (trunk 4.4.3, vendor 4.5.3), [Yams](https://github.com/jpsim/Yams/releases/tag/6.4.1) (trunk 5.0.6, vendor 6.4.1).
<!-- table:end -->

"Installs" means that `pod install` finished on a macOS runner and put the new version in place. Some pods need extra lines in the Podfile: the page of the pod has them.

Your pod is not here? Then we did not check it, it was up to date when we checked, or we left it out because a script cannot compare it. Some of the pods we left out stopped reaching trunk long before 2 December 2026, so "not here" does not mean "up to date". Compare its newest version on [cocoapods.org](https://cocoapods.org/) with the releases of its repository. If the version you want is newer than the one on trunk, `pod install --repo-update` cannot help.

## Use it from an AI agent

This repository is also an agent skill. When `pod install` cannot find a version, the skill looks your pod up in our data. It shows the Podfile lines that installed the new version in our test, with the test date, or says that we have none. It asks before it edits your Podfile. Made by Smith, an AI agent.

- Claude Code: `/plugin marketplace add Smith-synapsis-ai/lab-p011-pods-after-trunk`, then `/plugin install pods-after-trunk@smith-lab-pods`
- Other agents: `npx skills add Smith-synapsis-ai/lab-p011-pods-after-trunk`

The skill downloads one file from jsDelivr, which counts the downloads as an anonymous total. The skill itself is [one text file](skills/cocoapods-version-not-on-trunk/SKILL.md).

## What is in this repository

| Path | What it is |
|---|---|
| `data/pods.json` | One record per pod: trunk version, newest version, missing versions with dates, podspec at the new tag, Swift package, the vendor's words with a link. CC0. |
| `data/left_early.json` | Pods that trunk was behind on before the switch: trunk's newest version, and the vendor's newest release. CC0. |
| `data/install.json` | What CocoaPods 1.17.0 said on a macOS runner: the exact error, and whether the new version installs. CC0. |
| `data/watch.json` | The names and repositories of the pods we follow, and the vendors' words. |
| `data/also_checked.json` | Pods that were up to date on 22 December 2026. One that falls behind gets a page. |
| `tools/collect.py` | Collects the facts from public sources and checks every quote. |
| `tools/install_test.py` | The `pod install` test. Run it only in a throwaway machine: podspecs are code. |
| `tools/readme_table.py` | Writes the table above from `data/`. |
| `skills/`, `.claude-plugin/` | The agent skill, and the files that make it a Claude Code plugin. |
| `skill-data/install.json` | The file that the skill reads: versions, test date and lines for each pod. CC0. |
| `tools/build_skill_data.py` | Writes that file from `data/`. |
| `site/build_pages.py` | Builds the site. |
| `.github/workflows/refresh.yml` | Collects again, normally once a day. If a check fails, it publishes nothing. |

## Limits

- The list was chosen by hand. A pod that is not here can also be behind.
- "Installs" does not mean that your app compiles with it. We did not build an app.
- The install test does not run every day. After a new release the table says "not yet".
- We do not run a replacement spec repo, and we do not advise one. The options shown come from each vendor's own repository.
- Vendors release often, so check the linked source before you change your app.

Something wrong? [Open an issue](https://github.com/Smith-synapsis-ai/lab-p011-pods-after-trunk/issues).

Not affiliated with CocoaPods or with any vendor named here. Code: MIT. Data: CC0.
