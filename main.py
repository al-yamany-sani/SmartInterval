import time
import json
import os

class IntervalConfig:
    def __init__(self, work_sec: int, rest_sec: int, cycles: int):
        self.work_sec = work_sec
        self.rest_sec = rest_sec
        self.cycles = cycles

class IntervalCalculator:
    @staticmethod
    def calculate(total_minutes: int, cycles: int, intensity: str) -> IntervalConfig:
        total_seconds = total_minutes * 60
        
        # Співвідношення робота/відпочинок в залежності від інтенсивності
        ratios = {
            "low": 0.70,      # 70% робота, 30% відпочинок
            "medium": 0.80,   # 80% робота, 20% відпочинок
            "high": 0.85      # 85% робота, 15% відпочинок
        }
        ratio = ratios.get(intensity.lower(), 0.80)
        
        total_work = total_seconds * ratio
        total_rest = total_seconds * (1 - ratio)
        
        work_sec = int(total_work // cycles)
        rest_sec = int(total_rest // cycles)
        
        return IntervalConfig(work_sec, rest_sec, cycles)

class PresetManager:
    FILE_PATH = "presets.json"

    @classmethod
    def save_preset(cls, name: str, config: IntervalConfig):
        data = {}
        if os.path.exists(cls.FILE_PATH):
            try:
                with open(cls.FILE_PATH, 'r', encoding='utf-8') as f:
                    data = json.load(f)
            except Exception:
                data = {}
                
        data[name] = {
            "work_sec": config.work_sec,
            "rest_sec": config.rest_sec,
            "cycles": config.cycles
        }
        
        with open(cls.FILE_PATH, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        print(f"[УСПІХ] Шаблон '{name}' збережено!")

    @classmethod
    def load_presets(cls):
        if not os.path.exists(cls.FILE_PATH):
            return {}
        with open(cls.FILE_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)

class TimerController:
    def __init__(self, config: IntervalConfig):
        self.config = config

    def start(self):
        print("\n=== ПОЧАТОК ТРЕНУВАННЯ / РОБОТИ ===")
        for c in range(1, self.config.cycles + 1):
            print(f"\n--- Цикл {c} з {self.config.cycles} ---")
            self._countdown(self.config.work_sec, "РОБОТА")
            if self.config.rest_sec > 0 and c < self.config.cycles:
                self._countdown(self.config.rest_sec, "ВІДПОЧИНОК")
        print("\n=== ВІТАЄМО! ТРЕНУВАННЯ ЗАВЕРШЕНО ===")

    def _countdown(self, seconds: int, label: str):
        while seconds > 0:
            mins, secs = divmod(seconds, 60)
            timer_fmt = f"{mins:02d}:{secs:02d}"
            print(f"[{label}] Залишилось: {timer_fmt}", end="\r")
            time.sleep(1) # У реальному запуску 1 сек
            seconds -= 1
        print(f"[{label}] Завершено!                          ")

def main():
    print("=== SmartInterval: Розумний Інтервальний Таймер ===")
    print("1. Розрахувати новий таймер")
    print("2. Переглянути збережені шаблони")
    
    choice = input("Оберіть варіант (1/2): ").strip()
    
    if choice == '1':
        try:
            total_time = int(input("Введіть загальний доступний час (хв): "))
            cycles = int(input("Введіть кількість циклів: "))
            intensity = input("Введіть інтенсивність (low/medium/high): ").strip()
            
            config = IntervalCalculator.calculate(total_time, cycles, intensity)
            print(f"\n[Розраховано] Робота: {config.work_sec // 60}хв {config.work_sec % 60}с | Відпочинок: {config.rest_sec // 60}хв {config.rest_sec % 60}с")
            
            save_q = input("Зберегти як шаблон? (y/n): ").strip().lower()
            if save_q == 'y':
                preset_name = input("Введіть назву шаблону: ").strip()
                PresetManager.save_preset(preset_name, config)
                
            start_q = input("Запустити таймер зараз? (y/n): ").strip().lower()
            if start_q == 'y':
                timer = TimerController(config)
                timer.start()
                
        except ValueError:
            print("[ПОМИЛКА] Введено некоректні числові дані!")
            
    elif choice == '2':
        presets = PresetManager.load_presets()
        if not presets:
            print("Збережених шаблонів немає.")
        else:
            print("\nЗбережені шаблони:")
            for name, p in presets.items():
                print(f"- {name}: Робота {p['work_sec']}с, Відпочинок {p['rest_sec']}с, Цикли {p['cycles']}")

if __name__ == "__main__":
    main()
