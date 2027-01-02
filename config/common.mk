# SPDX-FileCopyrightText: The CobogOS contributors
# SPDX-License-Identifier: Apache-2.0

include vendor/cobogos/config/overlays.mk

# What CobogOS adds to any LineageOS product. Home and the apps of ours take the
# place of the upstream ones through "overrides" in their own definitions.
PRODUCT_PACKAGES += \
    CobogosClock \
    CobogosHome \
    CobogosPhone \
    CobogosDefaultsOverlay \
    CobogosPrivacyOverlay \
    CobogosWallpapers \
    fonts_customization.xml \
    SourceSans3-Light.ttf \
    SourceSans3-Regular.ttf \
    SourceSans3-Semibold.ttf \
    default-permissions-com.android.systemui.xml

PRODUCT_PRODUCT_PROPERTIES += \
    ro.cobogos.version=0.6

# Brise has no blur: what is behind a surface is covered or darkened. Apps are told that there is none.
PRODUCT_PRODUCT_PROPERTIES += \
    ro.surface_flinger.supports_background_blur=0 \
    persist.sysui.disableBlur=true

# Changes to resources that no runtime overlay may reach.
PRODUCT_PACKAGE_OVERLAYS += vendor/cobogos/overlay/static
PRODUCT_ENFORCE_RRO_EXCLUDED_OVERLAYS += vendor/cobogos/overlay/static

# The build of LineageOS puts this file in place of its own boot animation.
TARGET_BOOTANIMATION := vendor/cobogos/bootanimation/bootanimation.zip

# The wallpaper the system starts with, for the dark theme. The setup wizard sets that of the light one.
PRODUCT_COPY_FILES += \
    vendor/cobogos/wallpapers/res/drawable-nodpi/mural_dark.jpeg:$(TARGET_COPY_OUT_PRODUCT)/media/wallpaper.jpeg
PRODUCT_PRODUCT_PROPERTIES += \
    ro.config.wallpaper=/product/media/wallpaper.jpeg
