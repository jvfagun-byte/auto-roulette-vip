[app]

title = Auto Roulette VIP V2
package.name = autoroulettevipv2
package.domain = org.autoroulette

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,txt

version = 2.0
requirements = python3,kivy==2.3.0

orientation = portrait
fullscreen = 0

android.api = 33
android.minapi = 21
android.archs = arm64-v8a
android.allow_backup = True
android.accept_sdk_license = True

[buildozer]

log_level = 2
warn_on_root = 1
