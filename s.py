import os
# تنظیمات برای اجرای روان‌تر روی ویندوز
os.environ['KIVY_GL_BACKEND'] = 'angle_sdl2'

import kivy
from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.graphics import Color, Rectangle, RoundedRectangle
from kivy.clock import Clock
from kivy.core.window import Window
import random

# --- تنظیمات بازی ---
GRID_SIZE = 20  # اندازه هر خانه
GRID_WIDTH = 15 # تعداد خانه‌های افقی
GRID_HEIGHT = 20 # تعداد خانه‌های عمودی
FPS = 8

class SnakeGame(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # تنظیمات اولیه
        self.snake = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
        self.direction = (1, 0)
        self.food = self.generate_food()
        self.score = 0
        self.game_over = False
        self.paused = False
        
        # تنظیم اندازه ویجت
        self.size_hint = (None, None)
        self.size = (GRID_WIDTH * GRID_SIZE, GRID_HEIGHT * GRID_SIZE)
        self.pos_hint = {'center_x': 0.5, 'center_y': 0.5}
        
        # بایند کردن رویدادها
        Window.bind(on_touch_down=self.on_touch_down)
        Window.bind(on_touch_up=self.on_touch_up)
        
        # زمان‌بندی آپدیت
        Clock.schedule_interval(self.update, 1.0 / FPS)
        
        # متغیرهای تشخیص Swipe
        self.touch_start_pos = None

        # رسم اولیه
        self.draw_game()

    def generate_food(self):
        while True:
            food = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
            if food not in self.snake:
                return food

    def update(self, dt):
        if self.game_over or self.paused:
            return

        head_x, head_y = self.snake[0]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)

        # برخورد با دیوار
        if (new_head[0] < 0 or new_head[0] >= GRID_WIDTH or
            new_head[1] < 0 or new_head[1] >= GRID_HEIGHT):
            self.end_game()
            return

        # برخورد با خود
        if new_head in self.snake[1:]:
            self.end_game()
            return

        self.snake.insert(0, new_head)

        # خوردن غذا
        if new_head == self.food:
            self.score += 1
            self.food = self.generate_food()
            # سرعت بازی رو با هر غذا خوردن زیاد می‌کنیم
            Clock.unschedule(self.update)
            new_fps = min(FPS + self.score * 0.5, 20)
            Clock.schedule_interval(self.update, 1.0 / new_fps)
        else:
            self.snake.pop()

        self.draw_game()

    def draw_game(self):
        self.canvas.clear()
        with self.canvas:
            # پس‌زمینه
            Color(0.1, 0.1, 0.1)
            Rectangle(pos=self.pos, size=self.size)
            
            # خطوط شبکه (اختیاری)
            Color(0.15, 0.15, 0.15)
            for i in range(GRID_WIDTH):
                Rectangle(pos=(self.pos[0] + i * GRID_SIZE, self.pos[1]), size=(1, self.size[1]))
            for j in range(GRID_HEIGHT):
                Rectangle(pos=(self.pos[0], self.pos[1] + j * GRID_SIZE), size=(self.size[0], 1))

            # غذا (قرمز)
            Color(1, 0.3, 0.3)
            RoundedRectangle(
                pos=(self.pos[0] + self.food[0] * GRID_SIZE + 2, self.pos[1] + self.food[1] * GRID_SIZE + 2),
                size=(GRID_SIZE - 4, GRID_SIZE - 4),
                radius=[(5, 5), (5, 5), (5, 5), (5, 5)]
            )

            # مار (سبز)
            for i, segment in enumerate(self.snake):
                if i == 0: # سر مار (رنگ روشن‌تر)
                    Color(0.2, 0.9, 0.2)
                else: # بدن مار
                    Color(0.1, 0.7, 0.1)
                
                RoundedRectangle(
                    pos=(self.pos[0] + segment[0] * GRID_SIZE + 1, self.pos[1] + segment[1] * GRID_SIZE + 1),
                    size=(GRID_SIZE - 2, GRID_SIZE - 2),
                    radius=[(5, 5), (5, 5), (5, 5), (5, 5)]
                )

    def on_touch_down(self, instance, touch):
        if self.collide_point(*touch.pos):
            self.touch_start_pos = touch.pos
            return True

    def on_touch_up(self, instance, touch):
        if self.touch_start_pos and self.collide_point(*touch.pos):
            start_x, start_y = self.touch_start_pos
            end_x, end_y = touch.pos
            dx = end_x - start_x
            dy = end_y - start_y
            
            # تشخیص جهت Swipe
            if abs(dx) > abs(dy):
                # حرکت افقی
                if dx > 30 and self.direction != (-1, 0): # Swipe به راست
                    self.direction = (1, 0)
                elif dx < -30 and self.direction != (1, 0): # Swipe به چپ
                    self.direction = (-1, 0)
            else:
                # حرکت عمودی
                if dy > 30 and self.direction != (0, -1): # Swipe به بالا
                    self.direction = (0, 1)
                elif dy < -30 and self.direction != (0, 1): # Swipe به پایین
                    self.direction = (0, -1)
            
            self.touch_start_pos = None
            return True
        self.touch_start_pos = None

    def end_game(self):
        self.game_over = True
        Clock.unschedule(self.update)
        self.draw_game()
        # نمایش پیام باخت
        self.show_game_over()

    def show_game_over(self):
        self.canvas.clear()
        with self.canvas:
            Color(0, 0, 0)
            Rectangle(pos=self.pos, size=self.size)
            Color(1, 0, 0)
            # یک مستطیل بزرگ برای نمایش پیام
            Rectangle(pos=(self.pos[0] + 50, self.pos[1] + self.size[1]//2 - 50), size=(self.size[0] - 100, 100))
        
        # اضافه کردن متن
        label = Label(
            text=f"GAME OVER\nScore: {self.score}\nTap to Restart",
            font_size='30sp',
            color=(1, 1, 1, 1),
            halign='center',
            pos=(self.pos[0], self.pos[1] + self.size[1]//2 - 50),
            size=(self.size[0], 100),
            text_size=(self.size[0], None)
        )
        self.add_widget(label)
        Window.bind(on_touch_down=self.restart_game)

    def restart_game(self, instance, touch):
        if self.game_over:
            Window.unbind(on_touch_down=self.restart_game)
            self.parent.clear_widgets()
            self.parent.add_widget(SnakeGame())
            return True

class MobileSnakeApp(App):
    def build(self):
        Window.clearcolor = (0.05, 0.05, 0.05, 1) # پس‌زمینه تیره
        self.title = "Mobile Snake"
        
        # چیدمان اصلی
        main_layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # برچسب امتیاز
        self.score_label = Label(
            text="Score: 0",
            font_size='24sp',
            color=(1, 1, 1, 1),
            size_hint_y=0.1
        )
        main_layout.add_widget(self.score_label)
        
        # ویجت بازی
        self.game_widget = SnakeGame()
        main_layout.add_widget(self.game_widget)
        
        # برچسب راهنما
        self.help_label = Label(
            text="Swipe to move",
            font_size='16sp',
            color=(0.7, 0.7, 0.7, 1),
            size_hint_y=0.1
        )
        main_layout.add_widget(self.help_label)

        # زمان‌بندی برای آپدیت امتیاز
        Clock.schedule_interval(self.update_score, 0.1)
        
        return main_layout

    def update_score(self, dt):
        if hasattr(self, 'game_widget'):
            self.score_label.text = f"Score: {self.game_widget.score}"

if __name__ == '__main__':
    MobileSnakeApp().run()