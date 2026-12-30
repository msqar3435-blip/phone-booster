#!/usr/bin/env bash
set -e

echo "[1/4] تقليل زمن الحركات والانتقالات..."
settings put global window_animation_scale 0.5
settings put global transition_animation_scale 0.5
settings put global animator_duration_scale 0.5

echo "[2/4] تجميد تطبيقات الخلفية..."
settings put global cached_apps_freezer enabled 2>/dev/null || true

echo "[3/4] تنظيف كاش النظام..."
pm trim-caches 9999999999 2>/dev/null || true

echo "[4/4] تفعيل وضع عدم الإزعاج..."
cmd notification set_dnd on 2>/dev/null || true

echo "تم التطبيق بنجاح! لإرجاع الوضع الطبيعي غيّر 0.5 إلى 1.0.