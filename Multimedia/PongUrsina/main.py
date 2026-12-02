from ursina import Ursina, Entity, Text, held_keys, window, time, application, color, camera
from random import choice


app = Ursina(borderless=True)
window.title = "Pong"
window.borderless = True
window.fullscreen = True
window.vsync = True
window.exit_button.visible = False
window.cog_button.enabled = False
window.fps_counter.enabled = False
window.color = color.rgb32(8, 8, 20)

camera.orthographic = True
camera.fov = 10

CAMERA_WIDTH = 16
CAMERA_HEIGHT = 9
FIELD_HALF_WIDTH = 8.25
FIELD_HALF_HEIGHT = 4.25
WINNING_SCORE = 10

score_left = 0
score_right = 0
ball_active = True

for goal_x, goal_color in ((-7.9, color.rgb32(22, 16, 42)), (7.9, color.rgb32(38, 15, 34))):
    Entity(
        model="quad",
        color=goal_color,
        scale=(0.7, FIELD_HALF_HEIGHT * 2),
        position=(goal_x, 0, 1),
    )

for y in (-FIELD_HALF_HEIGHT, FIELD_HALF_HEIGHT):
    Entity(
        model="quad",
        color=color.rgb32(51, 204, 255),
        scale=(FIELD_HALF_WIDTH * 2, 0.045),
        position=(0, y, 0.5),
    )

for x, goal_color in (
    (-FIELD_HALF_WIDTH, color.rgb32(51, 204, 255)),
    (FIELD_HALF_WIDTH, color.rgb32(255, 89, 140)),
):
    Entity(
        model="quad",
        color=goal_color,
        scale=(0.045, FIELD_HALF_HEIGHT * 2),
        position=(x, 0, 0.5),
    )

for y in range(-4, 5):
    Entity(
        model="quad",
        color=color.rgb32(42, 91, 145),
        scale=(0.035, 0.28),
        position=(0, y, 0.5),
    )

left_paddle = Entity(
    model="quad",
    color=color.rgb32(51, 204, 255),
    scale=(0.25, 1.5),
    position=(-7, 0),
)
right_paddle = Entity(
    model="quad",
    color=color.rgb32(255, 89, 140),
    scale=(0.25, 1.5),
    position=(7, 0),
)
ball = Entity(
    model="quad",
    color=color.white,
    scale=(0.35, 0.35),
)

left_score_text = Text(
    text="P1  0",
    color=color.rgb32(51, 204, 255),
    origin=(0, 0),
    position=(-0.34, -0.37, -1),
    scale=1.4,
)
right_score_text = Text(
    text="P2  0",
    color=color.rgb32(255, 89, 140),
    origin=(0, 0),
    position=(0.34, -0.37, -1),
    scale=1.4,
)
instruction_text = Text(
    text="Jugador 1: W/S    |    Jugador 2: Flechas    |    R: reiniciar",
    origin=(0, 0),
    position=(0, -0.47),
    scale=0.8,
)


def reset_ball(direction=None):
    global ball_active

    ball.position = (0, 0)
    ball_active = True
    if direction is None:
        direction = choice((-1, 1))
    reset_ball.vx = direction * 5.2
    reset_ball.vy = choice((-3.8, -2.4, 2.4, 3.8))


def update():
    global score_left, score_right

    paddle_speed = 7

    if held_keys["w"]:
        left_paddle.y += paddle_speed * time.dt
    if held_keys["s"]:
        left_paddle.y -= paddle_speed * time.dt
    if held_keys["up arrow"]:
        right_paddle.y += paddle_speed * time.dt
    if held_keys["down arrow"]:
        right_paddle.y -= paddle_speed * time.dt

    left_paddle.y = max(-3.75, min(3.75, left_paddle.y))
    right_paddle.y = max(-3.75, min(3.75, right_paddle.y))

    if held_keys["r"]:
        reset_game()

    if held_keys["escape"]:
        application.quit()

    if not ball_active:
        return

    ball.x += reset_ball.vx * time.dt
    ball.y += reset_ball.vy * time.dt

    if ball.y > FIELD_HALF_HEIGHT:
        ball.y = FIELD_HALF_HEIGHT
        reset_ball.vy = -abs(reset_ball.vy)
    elif ball.y < -FIELD_HALF_HEIGHT:
        ball.y = -FIELD_HALF_HEIGHT
        reset_ball.vy = abs(reset_ball.vy)

    for paddle in (left_paddle, right_paddle):
        moving_toward_paddle = (
            (paddle == left_paddle and reset_ball.vx < 0)
            or (paddle == right_paddle and reset_ball.vx > 0)
        )
        if moving_toward_paddle and abs(ball.x - paddle.x) < 0.32:
            if abs(ball.y - paddle.y) < 0.92:
                offset = (ball.y - paddle.y) / 0.75
                reset_ball.vx = abs(reset_ball.vx) if paddle == left_paddle else -abs(reset_ball.vx)
                reset_ball.vy = 5.2 * offset
                ball.x = paddle.x + 0.33 if paddle == left_paddle else paddle.x - 0.33

    if ball.x < -FIELD_HALF_WIDTH:
        score_right += 1
        left_score_text.text = f"P1  {score_left}"
        right_score_text.text = f"P2  {score_right}"
        if score_right >= WINNING_SCORE:
            reset_game()
        else:
            reset_ball(direction=1)
    elif ball.x > FIELD_HALF_WIDTH:
        score_left += 1
        left_score_text.text = f"P1  {score_left}"
        right_score_text.text = f"P2  {score_right}"
        if score_left >= WINNING_SCORE:
            reset_game()
        else:
            reset_ball(direction=-1)


def reset_game():
    global score_left, score_right

    score_left = 0
    score_right = 0
    left_paddle.y = 0
    right_paddle.y = 0
    left_score_text.text = "P1  0"
    right_score_text.text = "P2  0"
    reset_ball()
    
reset_ball()
app.run()
