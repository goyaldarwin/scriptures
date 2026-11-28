"""Makes the iPhone app's Xcode project from apps/app.json, with XcodeGen (https://github.com/yonaskolb/XcodeGen).

python3 apps/ios/generate.py [--app=hinduism]   →   apps/ios/project/ (not committed: made fresh on every build)
then, on a Mac (the `ios` workflow does this): cd apps/ios/project && xcodegen && xcodebuild …

The app shows the website (https://<host><startPath>) in its own web view and adds what only an installed app can do
(docs/APPS.md): the daily reminder, ☰ › Downloads (offline reading kept by the site's service worker), the phone's share
sheet, a No internet screen and the Today's verse widget. Swift sources: apps/ios/App and apps/ios/Widget.
"""
import json, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
opt = {a.split('=', 1)[0][2:]: a.split('=', 1)[1] for a in sys.argv[1:] if a.startswith('--') and '=' in a}
cfg = json.load(open(os.path.join(ROOT, 'apps', 'app.json')))
app_id = opt.get('app', 'hinduism')
if app_id not in cfg['apps']: sys.exit('no app ' + app_id + ' in apps/app.json')
app = cfg['apps'][app_id]
ios = app.get('ios', {})
bundle = ios.get('bundleId') or app['packageId']
group = 'group.' + bundle
host = cfg['host']
out = os.path.join(HERE, 'project')
shutil.rmtree(out, ignore_errors=True); os.makedirs(os.path.join(out, 'Generated'))

# the values the Swift code reads (Config.swift), from apps/app.json
open(os.path.join(out, 'Generated', 'Config.swift'), 'w').write(f'''// Made by apps/ios/generate.py from apps/app.json. Do not edit.
import Foundation
enum Config {{
    static let appId = {json.dumps(app_id)}
    static let host = {json.dumps(host)}
    static let startPath = {json.dumps(app['startPath'])}
    static let appGroup = {json.dumps(group)}
    static let urlScheme = "scriptures"
}}
''')

# the app icon: one 1024 px picture (tools/store/icons/store-1024.png, tools/store/make_icons.py); Xcode makes every size
icons = os.path.join(out, 'Assets.xcassets', 'AppIcon.appiconset'); os.makedirs(icons)
shutil.copy(os.path.join(ROOT, 'tools', 'store', 'icons', 'store-1024.png'), os.path.join(icons, 'icon-1024.png'))
json.dump({'images': [{'filename': 'icon-1024.png', 'idiom': 'universal', 'platform': 'ios', 'size': '1024x1024'}], 'info': {'author': 'xcode', 'version': 1}},
          open(os.path.join(icons, 'Contents.json'), 'w'), indent=1)
json.dump({'info': {'author': 'xcode', 'version': 1}}, open(os.path.join(out, 'Assets.xcassets', 'Contents.json'), 'w'), indent=1)
accent = os.path.join(out, 'Assets.xcassets', 'AccentColor.colorset'); os.makedirs(accent)
r, g, b = (int(cfg['themeColor'][i:i + 2], 16) / 255 for i in (1, 3, 5))
json.dump({'colors': [{'color': {'color-space': 'srgb', 'components': {'red': f'{r:.3f}', 'green': f'{g:.3f}', 'blue': f'{b:.3f}', 'alpha': '1.000'}}, 'idiom': 'universal'}],
           'info': {'author': 'xcode', 'version': 1}}, open(os.path.join(accent, 'Contents.json'), 'w'), indent=1)

# Domains the web view may load pages from (WKAppBoundDomains, at most 10): the library, and YouTube's player for the
# recordings. Being app-bound is what lets the site's service worker run inside the app (offline reading, Downloads).
bound = [host, 'www.youtube.com', 'youtube.com', 'm.youtube.com', 'www.youtube-nocookie.com', 'accounts.google.com', 'www.google.com']
team = os.environ.get('ASC_TEAM_ID', '')
version, build = app['versionName'], os.environ.get('BUILD_NUMBER', str(app['versionCode']))
plist_common = {'CFBundleDisplayName': app['launcherName'], 'CFBundleShortVersionString': version, 'CFBundleVersion': build}

project = {
    'name': 'Scriptures',
    'options': {'bundleIdPrefix': bundle.rsplit('.', 1)[0], 'deploymentTarget': {'iOS': '17.0'}, 'createIntermediateGroups': True},
    'settings': {'base': {'DEVELOPMENT_TEAM': team, 'CODE_SIGN_STYLE': 'Automatic', 'MARKETING_VERSION': version, 'CURRENT_PROJECT_VERSION': build,
                          'SWIFT_VERSION': '5.0', 'TARGETED_DEVICE_FAMILY': '1', 'ENABLE_USER_SCRIPT_SANDBOXING': 'YES'}},
    'targets': {
        'Scriptures': {
            'type': 'application', 'platform': 'iOS',
            'sources': [{'path': '../App'}, {'path': '../Shared'}, {'path': 'Generated'}, {'path': 'Assets.xcassets'}],
            'settings': {'base': {'PRODUCT_BUNDLE_IDENTIFIER': bundle, 'ASSETCATALOG_COMPILER_APPICON_NAME': 'AppIcon', 'INFOPLIST_KEY_UILaunchScreen_Generation': 'YES',
                                  'CODE_SIGN_ENTITLEMENTS': 'Scriptures.entitlements'}},
            'entitlements': {'path': 'Scriptures.entitlements', 'properties': {'com.apple.security.application-groups': [group]}},
            'info': {'path': 'Info.plist', 'properties': dict(plist_common, **{
                'UILaunchScreen': {'UIColorName': 'AccentColor'},
                'UISupportedInterfaceOrientations': ['UIInterfaceOrientationPortrait'],
                'UIApplicationSceneManifest': {'UIApplicationSupportsMultipleScenes': False, 'UISceneConfigurations': {'UIWindowSceneSessionRoleApplication': [
                    {'UISceneConfigurationName': 'Default', 'UISceneDelegateClassName': '$(PRODUCT_MODULE_NAME).SceneDelegate'}]}},
                'WKAppBoundDomains': bound,
                'CFBundleURLTypes': [{'CFBundleURLName': bundle, 'CFBundleURLSchemes': ['scriptures']}],
                'ITSAppUsesNonExemptEncryption': False})},
            'dependencies': [{'target': 'ScripturesWidget'}],
        },
        'ScripturesWidget': {
            'type': 'app-extension', 'platform': 'iOS',
            'sources': [{'path': '../Widget'}, {'path': '../Shared'}, {'path': 'Generated'}],
            'settings': {'base': {'PRODUCT_BUNDLE_IDENTIFIER': bundle + '.widget', 'CODE_SIGN_ENTITLEMENTS': 'ScripturesWidget.entitlements',
                                  'LD_RUNPATH_SEARCH_PATHS': '$(inherited) @executable_path/Frameworks @executable_path/../../Frameworks'}},
            'entitlements': {'path': 'ScripturesWidget.entitlements', 'properties': {'com.apple.security.application-groups': [group]}},
            'info': {'path': 'Widget-Info.plist', 'properties': dict(plist_common, **{
                'CFBundleDisplayName': app['launcherName'],
                'NSExtension': {'NSExtensionPointIdentifier': 'com.apple.widgetkit-extension'}})},
        },
    },
}
json.dump(project, open(os.path.join(out, 'project.yml'), 'w'), indent=1)   # XcodeGen reads JSON as well as YAML
print('iPhone project →', os.path.relpath(out, ROOT), '·', app_id, bundle, version, '(' + build + ')', 'team ' + (team or '(none: simulator build only)'))
