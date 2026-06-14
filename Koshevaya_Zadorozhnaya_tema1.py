# Система управления задачами с приоритетами
# Реализовано: стек отмены (add/remove/update), очередь, БДП по дедлайну, интерактивное меню

from collections import deque


class Task:
    """ Класс, представляющий отдельную задачу в системе """

    def __init__(self, title, priority, duration, deadline):
        """ Инициализируем задачу с названием, приоритетом, временем и дедлайном """
        self.title = title
        self.priority = priority  # 1 - высокий, 2 - средний, 3 - низкий
        self.duration = duration  # время выполнения в часах
        self.deadline = deadline  # дата в формате 'YYYY-MM-DD'

    def __repr__(self):
        return f"Task('{self.title}', pri={self.priority}, {self.duration}ч, дедлайн={self.deadline})"


# Стек отмены 
class UndoStack:
    """ Класс для отмены последних действий """

    def __init__(self):
        """ Инициализируем пустой список для хранения истории действий """
        self.stack = []

    def push(self, action):
        """ Добавляем новое действие в стек истории """
        self.stack.append(action)

    def undo(self):
        """ Извлекаем последнее действие из стека для его отмены """
        if not self.stack:
            print("Нечего отменять!")
            return None
        return self.stack.pop()


# Очередь задач 
class TaskQueue:
    """ Класс очереди задач на исполнение """

    def __init__(self):
        """ Инициализируем двустороннюю очередь для эффективного извлечения """
        self.queue = deque()

    def add_task(self, task):
        """ Добавляем задачу в конец очереди """
        self.queue.append(task)

    def get_next_task(self):
        """ Извлекаем задачу из начала очереди для выполнения """
        if not self.queue:
            print("Очередь пуста!")
            return None
        return self.queue.popleft()

    def is_empty(self):
        """ Проверяем, пуста ли очередь в данный момент """
        return len(self.queue) == 0


# Бинарное дерево поиска по дедлайну 
class TaskNode:
    """Класс узла дерева, описывающего задачу"""

    def __init__(self, task):
        """Инициализируем новый узел дерева с задачей и ключом поиска"""
        self.key = task.deadline  # Ключом для поиска и сортировки выступает дедлайн
        self.task = task
        self.left_child = None
        self.right_child = None


class TaskBST:
    """ Класс бинарного дерева поиска для быстрого поиска по дедлайнам """

    def __init__(self):
        """ Инициализируем пустое дерево """
        self.root = None

    def insert(self, task):
        """ Добавление новой задачи в дерево """
        if self.root is None:
            self.root = TaskNode(task)
        else:
            self._insert_recursive(self.root, task)

    def _insert_recursive(self, current_node, task):
        """ Рекурсивный помощник для вставки узла по правилам БДП """
        if task.deadline < current_node.key:
            # Если дедлайн меньше текущего, уходим в левое поддерево
            if current_node.left_child is None:
                current_node.left_child = TaskNode(task)
            else:
                self._insert_recursive(current_node.left_child, task)
        else:
            # Если дедлайн больше или равен, уходим в правое поддерево
            if current_node.right_child is None:
                current_node.right_child = TaskNode(task)
            else:
                self._insert_recursive(current_node.right_child, task)

    def find_min_deadline(self):
        """ Поиск задачи с самым ранним дедлайном """
        if self.root is None:
            return None
        current = self.root
        while current.left_child is not None:
            current = current.left_child
        return current.task

    def find_max_deadline(self):
        """ Поиск задачи с самым поздним дедлайном """
        if self.root is None:
            return None
        current = self.root
        while current.right_child is not None:
            current = current.right_child
        return current.task

    def inorder_traversal(self, node=None, result=None):
        """ Рекурсивный симметричный обход для вывода задач по возрастанию дедлайна """
        if result is None:
            result = []

        if self.root is None:
            return result

        if node is None:
            node = self.root

        # Рекурсивно обходим левое дерево, затем корень, затем правое дерево
        if node.left_child:
            self.inorder_traversal(node.left_child, result)

        result.append(node.task)

        if node.right_child:
            self.inorder_traversal(node.right_child, result)

        return result


# Основная программа
class TaskManager:
    """ Класс менеджера для координации всех структур данных """

    def __init__(self):
        """ Инициализируем список задач, стек, очередь и дерево поиска """
        self.tasks = []
        self.undo_stack = UndoStack()
        self.task_queue = TaskQueue()
        self.bst = TaskBST()

    def rebuild_structures(self):
        """ Перестраивает дерево и очередь на основе текущего списка задач """
        self.task_queue = TaskQueue()
        self.bst = TaskBST()
        for task in self.tasks:
            self.task_queue.add_task(task)
            self.bst.insert(task)

    def add_task(self, title, priority, duration, deadline):
        """ Создает и добавляет новую задачу в систему """
        task = Task(title, priority, duration, deadline)
        self.tasks.append(task)
        self.task_queue.add_task(task)
        self.bst.insert(task)
        self.undo_stack.push(('add', task))
        print(f"Успешно добавлено: {task}")

    def remove_task(self, title):
        """ Удаляет задачу по её названию """
        for i, task in enumerate(self.tasks):
            if task.title == title:
                removed = self.tasks.pop(i)
                self.undo_stack.push(('remove', removed))
                self.rebuild_structures()
                print(f"Успешно удалено: {removed}")
                return
        print("Задача с таким названием не найдена!")

    def update_task(self, title, new_priority, new_duration, new_deadline):
        """ Изменяет параметры существующей задачи по её названию """
        for task in self.tasks:
            if task.title == title:
                # Сохраняем старое состояние полей для корректной отмены действия
                old_state = (task.title, task.priority, task.duration, task.deadline)

                task.priority = new_priority
                task.duration = new_duration
                task.deadline = new_deadline

                self.undo_stack.push(('update', old_state, task))
                self.rebuild_structures()
                print(f"Задача '{title}' успешно изменена!")
                return
        print("Задача не найдена для изменения!")

    def undo_last_action(self):
        """ Отменяет последнее совершенное пользователем действие """
        action = self.undo_stack.undo()
        if action is None:
            return

        action_type = action[0]

        if action_type == 'add':
            task_to_remove = action[1]
            self.tasks = [t for t in self.tasks if t.title != task_to_remove.title]
            print(f"Отменено добавление задачи: {task_to_remove.title}")

        elif action_type == 'remove':
            task_to_restore = action[1]
            self.tasks.append(task_to_restore)
            print(f"Отменено удаление задачи: {task_to_restore.title}")

        elif action_type == 'update':
            old_state = action[1]
            current_task = action[2]
            # Возвращаем полям объекта их старые значения
            current_task.priority = old_state[1]
            current_task.duration = old_state[2]
            current_task.deadline = old_state[3]
            print(f"Отменено изменение задачи: {old_state[0]}")

        # Синхронизируем дерево и очередь со списком задач после отмены
        self.rebuild_structures()

    def show_tasks_by_deadline(self):
        """ Выводит список всех текущих задач по возрастанию дедлайна """
        sorted_tasks = self.bst.inorder_traversal()
        if not sorted_tasks:
            print("Список задач пуст.")
            return
        print("\nЗадачи в порядке возрастания дедлайна:")
        for t in sorted_tasks:
            print(t)

    def show_earliest_deadline(self):
        """ Выводит задачу с самым близким дедлайном """
        task = self.bst.find_min_deadline()
        if task:
            print(f"\nСамый ранний дедлайн: {task}")
        else:
            print("\nЗадач нет!")

    def show_latest_deadline(self):
        """ Выводит задачу с самым далеким дедлайном """
        task = self.bst.find_max_deadline()
        if task:
            print(f"\nСамый поздний дедлайн: {task}")
        else:
            print("\nЗадач нет!")

    def get_next_task_from_queue(self):
        """ Забирает задачу из начала очереди на исполнение """
        task = self.task_queue.get_next_task()
        if task:
            print(f"\nВыполняется задача из очереди: {task}")
            # После взятия в работу удаляем её из общей базы данных системы
            self.tasks = [t for t in self.tasks if t.title != task.title]
            self.rebuild_structures()
        return task


# Консольный интерфейс
if __name__ == "__main__":
    manager = TaskManager()

    manager.add_task("Изучить Python", 1, 5, "2026-06-01")
    manager.add_task("Сделать лабу", 2, 3, "2026-05-30")
    manager.add_task("Почитать книгу", 3, 2, "2026-06-05")

    while True:
        print("\n--- Меню управления задачами ---")
        print("1. Добавить задачу")
        print("2. Удалить задачу")
        print("3. Изменить задачу")
        print("4. Отменить последнее действие ")
        print("5. Показать задачи по дедлайнам ")
        print("6. Найти самый ранний и поздний дедлайн")
        print("7. Взять следующую задачу на исполнение ")
        print("0. Выход")

        choice = input("Выберите пункт меню: ").strip()

        if choice == "1":
            title = input("Название: ")
            priority = int(input("Приоритет (1-высокий, 2-средний, 3-низкий): "))
            duration = float(input("Длительность (в часах): "))
            deadline = input("Дедлайн (YYYY-MM-DD): ")
            manager.add_task(title, priority, duration, deadline)

        elif choice == "2":
            title = input("Введите название задачи для удаления: ")
            manager.remove_task(title)

        elif choice == "3":
            title = input("Введите название задачи для изменения: ")
            new_priority = int(input("Новый приоритет (1-3): "))
            new_duration = float(input("Новая длительность (ч): "))
            new_deadline = input("Новый дедлайн (YYYY-MM-DD): ")
            manager.update_task(title, new_priority, new_duration, new_deadline)

        elif choice == "4":
            manager.undo_last_action()

        elif choice == "5":
            manager.show_tasks_by_deadline()

        elif choice == "6":
            manager.show_earliest_deadline()
            manager.show_latest_deadline()

        elif choice == "7":
            manager.get_next_task_from_queue()

        elif choice == "0":
            print("Программа завершена.")
            break
        else:
            print("Неверный ввод, попробуйте снова.")