class Room:
    def __init__(self, room_id, room_type, capacity, equipment):
        self.room_id = room_id
        self.room_type = room_type
        self.capacity = capacity
        self.equipment = set(equipment)
class Session:
    def __init__(self, course, section, strength,
                 room_type, equipment, time_slot):

        self.course = course
        self.section = section
        self.strength = strength
        self.room_type = room_type
        self.equipment = set(equipment)
        self.time_slot = time_slot
class ClassroomAllocator:
    def __init__(self, rooms):
        self.rooms = rooms
        self.allocations = []
        self.unallocated = []
        self.room_schedule = {}
        self.section_schedule = {}
    def convert_time(self, time_slot):
        try:
            start, end = time_slot.split("-")
            def to_minutes(value):
                hour, minute = map(int, value.strip().split(":"))
                if hour < 0 or hour > 23 or minute < 0 or minute > 59:
                    raise ValueError
                return hour * 60 + minute
            start_time = to_minutes(start)
            end_time = to_minutes(end)
            if end_time <= start_time:
                raise ValueError
            return start_time, end_time
        except ValueError:
            raise ValueError(
                "Invalid time slot!"
            )
    def is_overlapping(self, slot1, slot2):
        start1, end1 = self.convert_time(slot1)
        start2, end2 = self.convert_time(slot2)
        return start1 < end2 and start2 < end1
    def check_clash(self, room, session):
        room_entries = self.room_schedule.get(room.room_id, [])
        for entry in room_entries:
            if self.is_overlapping(entry[0], session.time_slot):
                return "Room is already occupied"
        section_entries = self.section_schedule.get(
            session.section, []
        )
        for entry in section_entries:
            if self.is_overlapping(entry[0], session.time_slot):
                return "Section already has another class"
        return None
    def find_room(self, session):
        suitable_rooms = []
        for room in self.rooms:
            if room.room_type != session.room_type:
                continue
            if room.capacity < session.strength:
                continue
            if not session.equipment.issubset(room.equipment):
                continue
            suitable_rooms.append(room)
        suitable_rooms.sort(key=lambda room: room.capacity)
        for room in suitable_rooms:
            clash = self.check_clash(room, session)
            if clash is None:
                return room
        return None
    def allocate_rooms(self, sessions):
        sessions.sort(
            key=lambda session: session.strength,
            reverse=True
        )
        for session in sessions:
            room = self.find_room(session)
            if room:
                self.allocations.append([
                    session.course,
                    session.section,
                    session.strength,
                    room.room_id,
                    room.room_type,
                    session.time_slot
                ])
                self.room_schedule.setdefault(
                    room.room_id, []
                ).append((session.time_slot, session))

                self.section_schedule.setdefault(
                    session.section, []
                ).append((session.time_slot, session))
            else:
                self.unallocated.append([
                    session.course,
                    session.section,
                    session.strength,
                    session.room_type,
                    session.time_slot,
                    self.get_failure_reason(session)
                ])
    def get_failure_reason(self, session):
        suitable_rooms = []
        for room in self.rooms:
            if room.room_type != session.room_type:
                continue
            if room.capacity < session.strength:
                continue
            if not session.equipment.issubset(room.equipment):
                continue
            suitable_rooms.append(room)
        if not suitable_rooms:
            return "No room satisfies capacity/type/equipment"
        room_available = any(
            self.check_clash(room, session) is None
            for room in suitable_rooms
        )
        if not room_available:
            return "Room or section scheduling clash"
        return "No suitable room available"
    def display_allocations(self):
        print("\n" + "=" * 85)
        print("              CLASSROOM AND LAB ALLOCATION REPORT")
        print("=" * 85)
        if not self.allocations:
            print("No sessions were allocated.")
            return
        headers = [
            "Course", "Section", "Strength",
            "Room", "Room Type", "Time Slot"
        ]
        print(
            f"{headers[0]:<15}{headers[1]:<12}"
            f"{headers[2]:<12}{headers[3]:<10}"
            f"{headers[4]:<15}{headers[5]:<15}"
        )
        print("-" * 85)
        for row in sorted(self.allocations, key=lambda x: x[5]):
            print(
                f"{row[0]:<15}{row[1]:<12}"
                f"{row[2]:<12}{row[3]:<10}"
                f"{row[4]:<15}{row[5]:<15}"
            )
    def display_unallocated(self):
        print("\n" + "=" * 85)
        print("                  UNALLOCATED SESSIONS")
        print("=" * 85)
        if not self.unallocated:
            print("All sessions have been successfully allocated!")
            return
        for item in self.unallocated:
            print(f"\nCourse: {item[0]}")
            print(f"Section: {item[1]}")
            print(f"Strength: {item[2]}")
            print(f"Room Type: {item[3]}")
            print(f"Time Slot: {item[4]}")
            print(f"Reason: {item[5]}")
            print("-" * 45)
def get_positive_integer(message):
    while True:
        try:
            value = int(input(message))
            if value <= 0:
                print("Please enter a number greater than zero.")
                continue
            return value
        except ValueError:
            print("Please enter a valid whole number.")
def get_session_details():
    sessions = []
    count = get_positive_integer(
        "Enter the number of sessions: "
    )
    for i in range(count):
        print(f"\nEnter details for Session {i + 1}")
        course = input("Course name: ").strip()
        section = input("Section name: ").strip()
        while not course or not section:
            print("Course and section cannot be empty.")
            course = input("Course name: ").strip()
            section = input("Section name: ").strip()
        strength = get_positive_integer(
            "Number of students: "
        )
        while True:
            room_type = input(
                "Required room type (Classroom/Lab): "
            ).strip().lower()
            if room_type in ["classroom", "lab"]:
                room_type = room_type.capitalize()
                break
            print("Enter either Classroom or Lab.")
        equipment_input = input(
            "Required equipment (comma separated, "
            "or press Enter for none): "
        ).strip()
        equipment = [
            item.strip().lower()
            for item in equipment_input.split(",")
            if item.strip()
        ]
        while True:
            time_slot = input(
                "Preferred time slot (e.g. 09:00-10:00): "
            ).strip()
            try:
                allocator_time_check = time_slot.split("-")
                if len(allocator_time_check) != 2:
                    raise ValueError
                start, end = allocator_time_check

                def check_time(value):
                    hour, minute = map(
                        int, value.strip().split(":")
                    )
                    if not (0 <= hour <= 23 and 0 <= minute <= 59):
                        raise ValueError
                    return hour * 60 + minute

                if check_time(end) <= check_time(start):
                    raise ValueError
                break
            except ValueError:
                print(
                    "Invalid time! Enter a slot like 09:00-10:00."
                )
        sessions.append(
            Session(
                course,
                section,
                strength,
                room_type,
                equipment,
                time_slot
            )
        )
    return sessions
def main():
    rooms = [
        Room("C101", "Classroom", 60,
             ["projector", "whiteboard"]),
        Room("C102", "Classroom", 40,
             ["projector", "whiteboard"]),
        Room("C103", "Classroom", 30,
             ["whiteboard"]),
        Room("L201", "Lab", 40,
             ["computers", "projector", "internet"]),
        Room("L202", "Lab", 30,
             ["computers", "internet"]),
        Room("L203", "Lab", 25,
             ["computers", "projector"])
    ]
    print("\nWELCOME TO THE INTELLIGENT CLASSROOM")
    print("AND LAB ALLOCATION SYSTEM")
    print("-" * 50)
    sessions = get_session_details()
    allocator = ClassroomAllocator(rooms)
    allocator.allocate_rooms(sessions)
    allocator.display_allocations()
    allocator.display_unallocated()
    print("\nAllocation process completed!")
if __name__ == "__main__":
    main()