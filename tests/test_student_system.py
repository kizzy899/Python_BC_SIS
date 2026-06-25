import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from student_information_system import StudentSystem


class InMemoryStudentSystem(StudentSystem):
    def __init__(self):
        super().__init__(Path("__missing_test_students.txt"))
        self.saved_snapshots = []

    def save_students(self):
        self.saved_snapshots.append(
            [
                f"{student.student_id}:{student.name}:{student.age}:{student.gender}:{student.score:g}"
                for student in self.students.values()
            ]
        )


class StudentSystemTest(unittest.TestCase):
    def test_loads_students_without_ids(self):
        data_file = Path(__file__).parent / "fixtures" / "students_without_ids.txt"
        system = StudentSystem(data_file)

        self.assertEqual(list(system.students), ["1", "2"])
        self.assertEqual(system.students["1"].name, "张三")
        self.assertEqual(system.students["2"].score, 85)
        self.assertEqual(len(system.blockchain.chain), 1)

    def test_add_update_delete_records_blocks(self):
        system = InMemoryStudentSystem()

        system.add_student_record("666", "李四", 18, "男", 88)
        system.add_student_record("789", "王芳", 20, "女", 95)
        system.update_student_record("666", age=65)
        removed = system.delete_student_record("666")

        self.assertEqual(removed.age, 65)
        self.assertEqual(list(system.students), ["789"])
        self.assertEqual(len(system.blockchain.chain), 5)
        self.assertEqual(system.saved_snapshots[-1], ["789:王芳:20:女:95"])

    def test_duplicate_student_id_is_rejected(self):
        system = InMemoryStudentSystem()
        system.add_student_record("666", "李四", 18, "男", 88)

        with self.assertRaises(ValueError):
            system.add_student_record("666", "李四", 19, "男", 90)


if __name__ == "__main__":
    unittest.main()
