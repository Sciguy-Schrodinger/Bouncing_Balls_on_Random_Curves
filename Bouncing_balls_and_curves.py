import pygame
import math
import random
import sys
import os

pygame.init()
width = 1000
height = 1000
clock = pygame.time.Clock()

screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("Bouncing Balls On Various Curves!")
my_font = pygame.font.SysFont('Arial', 30)

WHITE = (255,255,255)
BLACK = (0,0,0)

print("\n\nPress in window to place balls, press enter to start sim, press space to restart and press q to quit!\n\n")

curve_type = input("Curve type? (E for explicit (y=f(x)), I for implicit (F(x,y)=0)): ")

curve_str = input("Enter a curve for the balls to bounce off of: ")
e = float(input("Enter the elasticity, e (0 = perfectly inelastic, 1 = perfectly elastic): "))

iterations = int(input("Enter number of iterations used: "))
epsilon = float(input("Enter epsilon: "))

allowed = {name: getattr(math, name) for name in dir(math) if not name.startswith("_")}
allowed["abs"] = abs

ball_colours = [(255,0,0),(0,255,0),(0,0,255),(255,255,0),(0,255,255),(255,0,255)]

balls = []
radius = 5
num_balls = 0
max_speed = 10

points = []

gravity = 0.25

x_min = -10
x_max = 10
y_min = -10
y_max = 10

h = 0.0001

def f(x):
    try:
        return eval(curve_str, {"__builtins__": {}}, {**allowed, "x": x})
    except:
        return None
    
def F(x,y):
    try:
        return eval(curve_str, {"__builtins__": {}}, {**allowed, "x": x, "y": y})
    except:
        return 1

def screen_to_math_x(screen_x):
    return x_min + (screen_x/width) * (x_max - x_min)

def screen_to_math_y(screen_y):
    return y_min + (height - screen_y) / height * (y_max - y_min)

def math_to_screen(math_x,math_y):
    screen_x = int((math_x - x_min) / (x_max - x_min) * width)
    screen_y = int(height - (math_y - y_min) / (y_max - y_min) * height)
    return screen_x, screen_y

def get_curve_y_explicit(x):
    y = f(x)
    return y if y is not None and y_min <= y <= y_max else None

def get_curve_y_implicit(x,epsilon):
    y_values = []
    step = 0.1

    y = y_min
    while y < y_max:
        y_low = y
        y_high = y + step
        
        f_low = F(x,y_low)
        f_high = F(x,y_high)
        
        if f_low * f_high <= 0:
            for _ in range(iterations):
                y_mid = (y_low + y_high)/2.0
                f_mid = F(x,y_mid)

                if abs(f_mid) < epsilon:
                    y_values.append(y_mid)
                    break
                
                if f_low * f_mid < 0:
                    y_high = y_mid
                    f_high = f_mid

                else:
                    y_low = y_mid
                    f_low = f_mid
            else:
                y_values.append((y_low + y_high)/2.0)

        y += step
        
    return y_values

def curve_to_points():
    points = []
    step = 1

    all_points = []
    
    for sx in range(0,width,step):
        mx = screen_to_math_x(sx)
        y_list = get_curve_y_implicit(mx,epsilon)

        for my in y_list:
            if my is not None and y_min <= my <= y_max:
                sy = math_to_screen(mx,my)[1]
                all_points.append((sx,sy))

    all_points.sort(key=lambda p: (p[0],p[1]))

    points_by_x = {}
    for point in all_points:
        if point[0] not in points_by_x:
            points_by_x[point[0]] = []
        points_by_x[point[0]].append(point[1])

    upper_points = []
    lower_points = []

    for x in sorted(points_by_x.keys()):
        y_vals = sorted(points_by_x[x])
        if len(y_vals) >= 1:
            upper_points.append((x,min(y_vals)))
        if len(y_vals) >= 2:
            lower_points.append((x,max(y_vals)))
            
    return [upper_points, lower_points]

if curve_type == "E":
    points = []
    for sx in range(0,width):
        mx = screen_to_math_x(sx)
        my = f(mx)
        if my is not None and y_min <= my <= y_max:
            sy = math_to_screen(mx,my)[1]
            points.append((sx,sy))
        else:
            points.append(None)

elif curve_type == "I":
    points = curve_to_points()

def is_inside_curve(screen_x,screen_y):
    math_x = screen_to_math_x(screen_x)
    math_y = screen_to_math_y(screen_y)

    if curve_type == "E":
        curve_y = f(math_x)
        if curve_y is not None:
            return math_y <= curve_y
        return False

    else:
        try:
            val = eval(curve_str,{"__builtins__": {}},{**allowed, "x": math_x, "y": math_y})
            return val <= 0
        except:
            return False

def bounce_velocity(vx,vy,nx,ny,e):
    vn = vx * nx + vy * ny
    if vn < 0:
        new_vx = vx - (1 + e) * vn * nx
        new_vy = vy - (1 + e) * vn * ny
    else:
        new_vx = vx
        new_vy = -vy * e
        
    return new_vx, new_vy

def ball_collision(ball1,ball2):
    x1, y1 = ball1['x'], ball1['y']
    x2, y2 = ball2['x'], ball2['y']
    vx1, vy1 = ball1['vx'], ball1['vy']
    vx2, vy2 = ball2['vx'], ball2['vy']

    dx = x2 - x1
    dy = y2 - y1

    dist = math.sqrt(dx*dx + dy*dy)

    if dist < 2*radius:
        nx = dx/dist
        ny = dy/dist

        dvx = vx2 - vx1
        dvy = vy2 - vy1
        dvn = dvx*nx + dvy*ny

        if dvn < 0:
            ball1['vx'] += dvn*nx
            ball1['vy'] += dvn*ny
            ball2['vx'] -= dvn*nx
            ball2['vy'] -= dvn*ny

            overlap = 2*radius - dist
            correction = overlap/2
            ball1['x'] -= correction*nx
            ball1['y'] -= correction*ny
            ball2['x'] += correction*nx
            ball2['y'] += correction*ny
            
def derivative(f,x,h):
    return (f(x+h)-f(x-h))/(2*h)

def sim(ball_x, ball_y, vx, vy, inside_flag, prev_y):
    math_x = screen_to_math_x(ball_x)

    if curve_type == "E":
        curve_math_y = f(math_x)
        if curve_math_y is None:
            return vx, vy, ball_x, ball_y, False

        if curve_math_y < y_min or curve_math_y > y_max:
            return vx, vy, ball_x, ball_y, False
        
        curve_screen_y = math_to_screen(math_x, curve_math_y)[1]

        crossed_from_above = prev_y < curve_screen_y and ball_y > curve_screen_y
        if (abs(ball_y - curve_screen_y) <= radius or crossed_from_above) and vy > 0: 
            slope = derivative(f, math_x, h)
            nx = -slope
            ny = 1
            length = math.sqrt(nx*nx + ny*ny)
            if length > 0:
                nx /= length
                ny /= length

            new_vx, new_vy = bounce_velocity(vx,vy,nx,ny,e)

            penetration = ball_y - curve_screen_y
            scale = width/(x_max - x_min)
            dx = penetration*slope/scale
            new_x = ball_x - dx
            
            new_y = curve_screen_y - radius - 1
        
            return new_vx, new_vy, new_x, new_y, True
        
    elif curve_type == "I":
        y_list = get_curve_y_implicit(math_x, epsilon)
        if not y_list:
            return vx, vy, ball_x, ball_y, False

        top_y = min(y_list)
        bottom_y = max(y_list)
        top_screen_y = math_to_screen(math_x, top_y)[1]
        bottom_screen_y = math_to_screen(math_x, bottom_y)[1]

        if ball_y >= bottom_screen_y and vy > 0 and not inside_flag:
            return vx, vy, ball_x, ball_y, False
        
        if ball_y + radius >= bottom_screen_y and vy > 0 and not inside_flag:
            slope = derivative(f, math_x, h) if curve_type == "E" else 0
            nx = -slope
            ny = 1
            length = math.sqrt(nx*nx + ny*ny)
            if length > 0:
                nx /= length
                ny /= length

            new_vx, new_vy = bounce_velocity(vx,vy,nx,ny,e)
            new_x = ball_x
            new_y = bottom_screen_y - radius - 1
            return new_vx, new_vy, new_x, new_y, True
        
        if inside_flag and ball_y + radius >= top_screen_y and vy > 0:
            slope = derivative(f, math_x, h) if curve_type == "E" else 0
            nx = -slope
            ny = 1
            length = math.sqrt(nx*nx + ny*ny)
            if length > 0:
                nx /= length
                ny /= length

            new_vx, new_vy = bounce_velocity(vx,vy,nx,ny,e);
            new_y = top_screen_y - radius - 1
            return new_vx, new_vy, ball_x, new_y, True

        if inside_flag and ball_y + radius <= bottom_screen_y and vy < 0:
            slope = derivative(f, math_x, h) if curve_type == "E" else 0
            nx = -slope
            ny = 1
            length = math.sqrt(nx*nx + ny*ny)
            if length > 0:
                nx /= length
                ny /= length

            new_vx, new_vy = bounce_velocity(vx,vy,nx,ny,e);
            new_y = bottom_screen_y + radius + 1
            return new_vx, new_vy, ball_x, new_y, True

    return vx, vy, ball_x, ball_y, False

Num_balls_text = my_font.render("Number of balls: "+ str(num_balls),True,(255,0,0))
function_text = my_font.render("Curve: "+ curve_str,True,(255,0,0))
elasticity_text = my_font.render("Elasticity: "+ str(e),True,(255,0,0))
iterations_text = my_font.render("Iterations used: "+str(iterations),True,(255,0,0))
epsilon_text = my_font.render("Epsilon used: "+str(epsilon),True,(255,0,0))

running = True
start = False

while running:
    screen.fill(BLACK)
    dt = clock.tick(60)/1000.0

    screen.blit(Num_balls_text,(0.65*width,0))
    screen.blit(function_text,(0.65*width,30))
    screen.blit(elasticity_text,(0.65*width,60))
    screen.blit(epsilon_text,(0.65*width,90))
    screen.blit(iterations_text,(0.65*width,120))

    if curve_type == "E":
        for i in range(len(points) - 1):
            if points[i] and points[i + 1]:
                pygame.draw.line(screen, WHITE, points[i], points[i + 1], 3)
    else:
        for curve_segment in points:
            if len(curve_segment) > 1:
                for i in range(len(curve_segment) - 1):
                    pygame.draw.line(screen, WHITE, curve_segment[i], curve_segment[i + 1], 2)
                
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                num_balls += 1
                Num_balls_text = my_font.render("Number of balls: "+ str(num_balls),True,(255,0,0))
                mouse_x, mouse_y = pygame.mouse.get_pos()
                mouse_math_x = screen_to_math_x(mouse_x)
                mouse_math_y = screen_to_math_y(mouse_y)
                
                if F(mouse_math_x,mouse_math_y) <= 0:
                    is_inside = True
                elif F(mouse_math_x,mouse_math_y) > 0:
                    is_inside = False

                balls.append({'x': mouse_x, 'y': mouse_y, 'vx': random.uniform(-3,3), 'vy': random.uniform(-3,3), 'colour': random.choice(ball_colours), 'inside': is_inside})
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                start = True
            if event.key == pygame.K_SPACE:
                python = sys.executable
                os.execl(python,python,*sys.argv)
            if event.key == pygame.K_q:
                pygame.quit()
                sys.exit()
                
    if start:
        for ball in balls:
            prev_y = ball['y']
            
            ball['vy'] += gravity
            ball['x'] += ball['vx']
            ball['y'] += ball['vy']

            new_vx, new_vy, new_x, new_y, collided = sim(ball['x'],ball['y'],ball['vx'],ball['vy'],ball['inside'],prev_y)
            
            if collided:
                ball['vx'] = new_vx
                ball['vy'] = new_vy
                ball['x'] = new_x
                ball['y'] = new_y

            if ball['vx'] > max_speed:
                ball['vx'] = max_speed
            if ball['vx'] < -max_speed:
                ball['vx'] = -max_speed
            if ball['vy'] > max_speed:
                ball['vy'] = max_speed
            if ball['vy'] < -max_speed:
                ball['vy'] = -max_speed
                
            pygame.draw.circle(screen,ball['colour'],(int(ball['x']),int(ball['y'])),radius)

            if ball['x'] < 0 or ball['x'] > width or ball['y'] > height:
                num_balls -= 1
                Num_balls_text = my_font.render("Number of balls: "+ str(num_balls),True,(255,0,0))
                balls.remove(ball)
                
        for i in range(len(balls)):
            for j in range(i+1,len(balls)):
                ball_collision(balls[i],balls[j])
                
    else:
        for ball in balls:
            pygame.draw.circle(screen,ball['colour'],(int(ball['x']),int(ball['y'])),radius)    
            
    pygame.display.flip()

pygame.quit()
