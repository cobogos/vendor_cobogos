# SPDX-FileCopyrightText: The CobogOS contributors
# SPDX-License-Identifier: Apache-2.0

# CobogOS for the emulator. The name starts with lineage_ because the LineageOS build applies its
# own base only to products named that way, and changing that would be a fork of the build system.
# With sdk_ after it, the build also packs the image for the emulator (emu_img_zip).

$(call inherit-product, vendor/lineage/build/target/product/lineage_sdk_phone_x86_64.mk)
$(call inherit-product, vendor/cobogos/config/common.mk)

PRODUCT_NAME := lineage_sdk_cobogos_x86_64
PRODUCT_MODEL := CobogOS for the emulator
PRODUCT_BRAND := CobogOS
