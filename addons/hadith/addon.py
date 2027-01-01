"""إضافة «الحديث الشريف» (البند 153): تصفح أحاديث الكتب الستة من ملفات بيانات موثّقة المصدر (web/data).

لا يُؤلَّف فيها أي نص: كل سجل له `source` يشير إلى سجل المصدر في books.json، وما لا يوجد يُكتب «غير متوفر في المصادر».
المحتوى إسلامي: يختفي مربعه من التلفاز عند إطفاء «المحتوى الإسلامي» (البند 120).
"""
from __future__ import annotations

from flask import jsonify

from homenas.addons import Router
from homenas.core import islamic_on

router = Router()


@router.get("/status")
def status():
    return jsonify(ok=True, islamic=islamic_on())


def tv_visible(u) -> bool:
    return islamic_on()
