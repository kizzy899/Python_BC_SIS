import hashlib
import json
import time
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class Student:
    student_id: str
    name: str
    age: int
    gender: str
    score: float


class Block:
    def __init__(self, index, timestamp, action, data, previous_hash):
        self.index = index
        self.timestamp = timestamp
        self.action = action
        self.data = data
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        block_content = {
            "index": self.index,
            "timestamp": self.timestamp,
            "action": self.action,
            "data": self.data,
            "previous_hash": self.previous_hash,
        }
        raw = json.dumps(block_content, ensure_ascii=False, sort_keys=True)
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def display(self):
        print(f"Block ID: {self.index}")
        print(f"Timestamp: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(self.timestamp))}")
        print(f"Action: {self.action}")
        print(f"Data: {json.dumps(self.data, ensure_ascii=False)}")
        print(f"Previous Hash: {self.previous_hash}")
        print(f"Hash: {self.hash}")


class Blockchain:
    def __init__(self):
        self.chain = [self.create_genesis_block()]

    def create_genesis_block(self):
        return Block(0, time.time(), "Genesis Block", {"message": "Student system started"}, "0")

    def add_block(self, action, data):
        previous_hash = self.chain[-1].hash
        block = Block(len(self.chain), time.time(), action, data, previous_hash)
        self.chain.append(block)

    def display(self):
        for block in self.chain:
            print("-" * 70)
            block.display()
        print("-" * 70)


class StudentSystem:
    def __init__(self, data_file):
        self.data_file = Path(data_file)
        self.students = {}
        self.blockchain = Blockchain()
        self.load_students()

    def load_students(self):
        if not self.data_file.exists():
            return

        next_id = 1
        for line in self.data_file.read_text(encoding="utf-8").splitlines():
            line = line.strip().lstrip("\ufeff")
            if not line:
                continue

            parts = line.split(":")
            try:
                if len(parts) == 5:
                    student_id, name, age, gender, score = parts
                elif len(parts) == 4:
                    name, age, gender, score = parts
                    student_id = str(next_id)
                    next_id += 1
                else:
                    print(f"跳过格式错误的数据: {line}")
                    continue

                self.students[student_id] = Student(
                    student_id=student_id,
                    name=name,
                    age=int(age),
                    gender=gender,
                    score=float(score),
                )
            except ValueError:
                print(f"跳过数值错误的数据: {line}")

    def save_students(self):
        self.data_file.parent.mkdir(parents=True, exist_ok=True)
        lines = [
            f"{student.student_id}:{student.name}:{student.age}:{student.gender}:{student.score:g}"
            for student in self.students.values()
        ]
        self.data_file.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")

    def add_student_record(self, student_id, name, age, gender, score):
        if not student_id:
            raise ValueError("学生 ID 不能为空。")
        if student_id in self.students:
            raise ValueError("该学生 ID 已存在。")

        student = Student(student_id, name, int(age), gender, float(score))
        self.students[student_id] = student
        self.save_students()
        self.blockchain.add_block("Add Student", asdict(student))
        return student

    def delete_student_record(self, student_id):
        student = self.students.pop(student_id, None)
        if student is None:
            raise KeyError("未找到该学生。")

        self.save_students()
        self.blockchain.add_block("Delete Student", asdict(student))
        return student

    def update_student_record(self, student_id, name=None, age=None, gender=None, score=None):
        old_student = self.students.get(student_id)
        if old_student is None:
            raise KeyError("未找到该学生。")

        new_student = Student(
            student_id=student_id,
            name=name if name is not None else old_student.name,
            age=int(age) if age is not None else old_student.age,
            gender=gender if gender is not None else old_student.gender,
            score=float(score) if score is not None else old_student.score,
        )
        self.students[student_id] = new_student
        self.save_students()
        self.blockchain.add_block(
            "Update Student",
            {"before": asdict(old_student), "after": asdict(new_student)},
        )
        return new_student
    def add_student(self):
        student_id = input("请输入学生 ID: ").strip()
        if not student_id:
            print("学生 ID 不能为空。")
            return
        if student_id in self.students:
            print("该学生 ID 已存在。")
            return

        student = self.read_student_fields(student_id)
        if student is None:
            return

        self.students[student_id] = student
        self.save_students()
        self.blockchain.add_block("Add Student", asdict(student))
        print("学生信息添加成功。")

    def delete_student(self):
        student_id = input("请输入要删除的学生 ID: ").strip()
        student = self.students.pop(student_id, None)
        if student is None:
            print("未找到该学生。")
            return

        self.save_students()
        self.blockchain.add_block("Delete Student", asdict(student))
        print("学生信息删除成功。")

    def update_student(self):
        student_id = input("请输入要更新的学生 ID: ").strip()
        old_student = self.students.get(student_id)
        if old_student is None:
            print("未找到该学生。")
            return

        print("直接回车表示保留原信息。")
        name = input(f"请输入姓名 [{old_student.name}]: ").strip() or old_student.name
        age_text = input(f"请输入年龄 [{old_student.age}]: ").strip()
        gender = input(f"请输入性别 [{old_student.gender}]: ").strip() or old_student.gender
        score_text = input(f"请输入成绩 [{old_student.score:g}]: ").strip()

        try:
            age = int(age_text) if age_text else old_student.age
            score = float(score_text) if score_text else old_student.score
        except ValueError:
            print("年龄必须是整数，成绩必须是数字。")
            return

        new_student = Student(student_id, name, age, gender, score)
        self.students[student_id] = new_student
        self.save_students()
        self.blockchain.add_block(
            "Update Student",
            {"before": asdict(old_student), "after": asdict(new_student)},
        )
        print("学生信息更新成功。")

    def get_student(self):
        student_id = input("请输入要查询的学生 ID: ").strip()
        student = self.students.get(student_id)
        if student is None:
            print("未找到该学生。")
            return
        self.print_student(student)

    def list_students(self):
        if not self.students:
            print("当前没有学生信息。")
            return

        print("所有学生信息如下：")
        for student in self.students.values():
            self.print_student(student)

    def read_student_fields(self, student_id):
        name = input("请输入姓名: ").strip()
        age_text = input("请输入年龄: ").strip()
        gender = input("请输入性别: ").strip()
        score_text = input("请输入成绩: ").strip()

        if not all([name, age_text, gender, score_text]):
            print("所有字段都不能为空。")
            return None

        try:
            return Student(student_id, name, int(age_text), gender, float(score_text))
        except ValueError:
            print("年龄必须是整数，成绩必须是数字。")
            return None

    @staticmethod
    def print_student(student):
        print(
            f"ID: {student.student_id}, 姓名: {student.name}, "
            f"年龄: {student.age}, 性别: {student.gender}, 成绩: {student.score:g}"
        )


def choose_data_file():
    docs_file = Path("docs") / "students.txt"
    root_file = Path("students.txt")
    if docs_file.exists():
        return docs_file
    return root_file


def show_menu():
    print()
    print("Student Information Management System")
    print("1. Add Student")
    print("2. Delete Student")
    print("3. Update Student")
    print("4. Get Student")
    print("5. List All Students")
    print("6. View Blockchain")
    print("7. Exit")


def main():
    system = StudentSystem(choose_data_file())

    while True:
        show_menu()
        choice = input("请选择操作: ").strip()

        if choice == "1":
            system.add_student()
        elif choice == "2":
            system.delete_student()
        elif choice == "3":
            system.update_student()
        elif choice == "4":
            system.get_student()
        elif choice == "5":
            system.list_students()
        elif choice == "6":
            system.blockchain.display()
        elif choice == "7":
            print("已退出学生信息管理系统。")
            break
        else:
            print("无效选项，请输入 1-7。")


if __name__ == "__main__":
    main()


