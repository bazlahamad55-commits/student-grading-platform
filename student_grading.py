import json

DATA_FILE = "students_data.json"
REPORT_FILE = "students_report.txt"


def load_data():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            loaded = json.load(f)
            return {int(k): v for k, v in loaded.items()}
    except FileNotFoundError:
        return {}


def save_data(students):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(students, f, ensure_ascii=False, indent=2)
    print(f"تم حفظ البيانات في ملف {DATA_FILE}")


def calculate_grade(avg, grades):
    if any(m < 50 for m in grades):
        return "راسب في ماده"
    elif avg >= 90:
        return "ممتاز"
    elif avg >= 80:
        return "جيد جدا"
    elif avg >= 70:
        return "جيدا"
    elif avg >= 60:
        return "مقبول"
    elif avg >= 49:
        return "ضعيف"
    else:
        return "راسب"


def recalculate_student(student):
    student["total"] = sum(student["grades"])
    student["avg"] = round(student["total"] / len(student["grades"]), 2)
    student["grade"] = calculate_grade(student["avg"], student["grades"])


def format_student_card(s):
    lines = [
        "=========================================",
        f"رقم التسلسل: {s['order']} | الرقم الأكاديمي: {s['id']}",
        f"الاسم: {s['name']}",
        f"درجات المواد: {s['grades']}",
    ]
    failed_subjects = [
        f"المادة {idx + 1} ({mark})"
        for idx, mark in enumerate(s["grades"])
        if mark < 50
    ]
    if failed_subjects:
        lines.append("مواد الرسوب (<50): " + "، ".join(failed_subjects))
    lines.append(f"المجموع الكلي: {s['total']} | المعدل: {s['avg']} | التقدير: {s['grade']}")
    lines.append("=========================================")
    return "\n".join(lines)


def print_student_card(s):
    print(format_student_card(s))


def read_score(prompt):
    while True:
        try:
            val = float(input(prompt))
            if 0 <= val <= 100:
                return val
            print("الدرجة يجب أن تكون بين 0 و 100 فقط!")
        except ValueError:
            print("يرجى إدخال رقم صحيح أو عشري دون نص!")


def add_students(students):
    while True:
        try:
            x = int(input("ادخل عدد الطلاب المراد تسجيلهم (أو 0 للعودة): "))
            if x == 0:
                return
            if x > 0:
                break
            print("يرجى إدخال عدد أكبر من صفر أو 0 للعودة.")
        except ValueError:
            print("يرجى كتابة عدد صحيح فقط!!")

    used_ids = set(students.keys())
    next_order = max((s.get("order", 0) for s in students.values()), default=0) + 1

    for offset in range(x):
        p = next_order + offset
        print("\n=========================")
        print(f"==== الطالب رقم : {p} =====")
        name = input("ادخل اسم الطالب الرباعي : ").strip()
        while not name:
            name = input("الاسم لا يمكن أن يكون فارغاً، أدخل الاسم: ").strip()

        while True:
            try:
                student_id = int(input("ادخل رقم الطالب الاكاديمي :"))
                if student_id in used_ids:
                    print("هذا الرقم الأكاديمي مسجل مسبقاً! يرجى إدخال رقم آخر.")
                else:
                    used_ids.add(student_id)
                    break
            except ValueError:
                print("يرجاء كتابة عدد صحيح فقط!!")

        grades = [read_score(f"ادخل درجة المادة {idx} (0-100): ") for idx in range(1, 5)]
        total = sum(grades)
        avg = round(total / 4, 2)
        grade = calculate_grade(avg, grades)

        students[student_id] = {
            "order": p,
            "name": name,
            "id": student_id,
            "grades": grades,
            "total": total,
            "avg": avg,
            "grade": grade,
        }
        print_student_card(students[student_id])
        save_data(students)

        if offset < x - 1:
            cont = input("هل تريد متابعة تسجيل باقي الطلاب؟ (نعم / لا للعودة للقائمة): ").strip()
            if cont != "نعم":
                print("تم إيقاف التسجيل والعودة إلى القائمة الرئيسية.")
                break


def search_student(students):
    if not students:
        print("لا توجد بيانات طلاب للبحث فيها.")
        return

    while True:
        print("\n--- الاستعلام عن نتيجة طالب ---")
        print("1. البحث بالرقم الأكاديمي")
        print("2. البحث برقم التسلسل")
        print("3. البحث بالاسم")
        print("0. العودة للقائمة الرئيسية")
        mode = input("اختر طريقة البحث: ").strip()

        if mode == "0":
            break
        elif mode == "1":
            try:
                search_id = int(input("أدخل الرقم الأكاديمي: "))
                if search_id in students:
                    print_student_card(students[search_id])
                else:
                    print("لا يوجد طالب بهذا الرقم الأكاديمي.")
            except ValueError:
                print("يرجى إدخال رقم صحيح.")
        elif mode == "2":
            try:
                search_order = int(input("أدخل رقم التسلسل: "))
                found = next((s for s in students.values() if s.get("order") == search_order), None)
                if found:
                    print_student_card(found)
                else:
                    print("لا يوجد طالب بهذا الرقم.")
            except ValueError:
                print("يرجى إدخال رقم صحيح.")
        elif mode == "3":
            query = input("أدخل اسم الطالب (أو جزءاً من الاسم): ").strip().lower()
            if not query:
                print("يرجى إدخال نص للبحث.")
                continue
            matches = [s for s in students.values() if query in s["name"].lower()]
            if matches:
                print(f"تم العثور على {len(matches)} نتيجة:")
                for s in matches:
                    print_student_card(s)
            else:
                print("لا يوجد طالب مطابق لهذا الاسم.")
        else:
            print("اختر 1 أو 2 أو 3 أو 0 فقط.")


def edit_student_grade(students):
    if not students:
        print("لا يوجد طلاب مسجلون لتعديل درجاتهم.")
        return

    try:
        edit_id = int(input("أدخل الرقم الأكاديمي للطالب: "))
        if edit_id not in students:
            print("لا يوجد طالب بهذا الرقم الأكاديمي.")
            return

        st = students[edit_id]
        print(f"الطالب: {st['name']} | الدرجات الحالية: {st['grades']}")
        print("1. تعديل مادة واحدة (1 - 4)")
        print("2. إعادة إدخال جميع المواد الأربع")
        edit_mode = input("اختر نوع التعديل: ").strip()

        if edit_mode == "1":
            subj_num = int(input("اختر رقم المادة للتعديل (1 - 4): "))
            if 1 <= subj_num <= 4:
                new_mark = read_score("أدخل الدرجة الجديدة (0-100): ")
                st["grades"][subj_num - 1] = new_mark
                recalculate_student(st)
                print("تم التحديث! المعدل الجديد:", st["avg"], "- التقدير:", st["grade"])
                save_data(students)
            else:
                print("رقم المادة يجب أن يكون من 1 إلى 4.")
        elif edit_mode == "2":
            st["grades"] = [read_score(f"ادخل درجة المادة {idx} الجديدة (0-100): ") for idx in range(1, 5)]
            recalculate_student(st)
            print("تم تحديث جميع المواد! المعدل الجديد:", st["avg"], "- التقدير:", st["grade"])
            save_data(students)
        else:
            print("خيار غير صحيح.")
    except ValueError:
        print("يرجى إدخال قيمة رقمية صحيحة.")


def delete_student(students):
    if not students:
        print("لا يوجد طلاب مسجلون للحذف.")
        return

    try:
        del_id = int(input("أدخل الرقم الأكاديمي للطالب المراد حذفه: "))
        if del_id not in students:
            print("لا يوجد طالب بهذا الرقم الأكاديمي.")
            return

        st = students[del_id]
        confirm = input(f"هل أنت متأكد من حذف الطالب ({st['name']})؟ (نعم / لا): ").strip()
        if confirm == "نعم":
            del students[del_id]
            save_data(students)
            print("تم حذف سجل الطالب بنجاح.")
        else:
            print("تم إلغاء عملية الحذف.")
    except ValueError:
        print("يرجى إدخال رقم صحيح.")


def build_report_text(students):
    all_avgs = [s["avg"] for s in students.values()]
    top_student = max(students.values(), key=lambda s: s["avg"])
    low_student = min(students.values(), key=lambda s: s["avg"])
    class_avg = round(sum(all_avgs) / len(all_avgs), 2)

    failed_count = sum(1 for s in students.values() if "راسب" in s["grade"])
    passed_count = len(students) - failed_count
    ranked_students = sorted(students.values(), key=lambda s: s["avg"], reverse=True)

    lines = [
        "================ إحصائيات الصف ================",
        f"عدد الطلاب المسجلين: {len(students)}",
        f"متوسط درجات الصف: {class_avg}",
        f"أعلى معدل: {top_student['avg']} - {top_student['name']}",
        f"أقل معدل: {low_student['avg']} - {low_student['name']}",
        f"عدد الناجحين: {passed_count}",
        f"عدد الراسبين: {failed_count}",
        "",
        "================ ترتيب الطلاب حسب المعدل ================",
    ]

    for rank, s in enumerate(ranked_students, start=1):
        lines.append(f"{rank}. {s['name']} - المعدل: {s['avg']} ({s['grade']})")

    lines.append("")
    lines.append("================ كشف كامل بالطلاب ================")
    for s in students.values():
        lines.append(
            f"#{s['order']} | الاسم: {s['name']} | الرقم: {s['id']} | "
            f"المواد: {s['grades']} | المجموع: {s['total']} | "
            f"المعدل: {s['avg']} | التقدير: {s['grade']}"
        )

    return "\n".join(lines)


def export_report(report_text):
    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        f.write(report_text)
    print(f"تم تصدير التقرير بنجاح إلى الملف: {REPORT_FILE}")


def show_reports(students):
    if not students:
        print("لا توجد بيانات طلاب لعرض التقارير.")
        return

    report_text = build_report_text(students)
    print("\n" + report_text)

    export_choice = input("\nهل تريد تصدير هذا التقرير إلى ملف نصي؟ (نعم / لا): ").strip()
    if export_choice == "نعم":
        export_report(report_text)


def main():
    students = load_data()
    print("=========================================")
    print("     منصة إدارة درجات الطلاب المتكاملة")
    print("=========================================")

    while True:
        print("\nالقائمة الرئيسية:")
        print("1. تسجيل طلاب جدد")
        print("2. الاستعلام عن نتيجة طالب")
        print("3. تعديل درجات طالب")
        print("4. حذف سجل طالب")
        print("5. عرض إحصائيات وترتيب وكشف الصف (مع إمكانية التصدير)")
        print("0. حفظ وخروج")

        choice = input("اختر رقم العملية: ").strip()

        if choice == "1":
            add_students(students)
        elif choice == "2":
            search_student(students)
        elif choice == "3":
            edit_student_grade(students)
        elif choice == "4":
            delete_student(students)
        elif choice == "5":
            show_reports(students)
        elif choice == "0":
            save_data(students)
            print("تم إنهاء البرنامج بأمان.")
            break
        else:
            print("خيار غير صحيح، يرجى اختيار رقم من القائمة.")


if __name__ == "__main__":
    main()
