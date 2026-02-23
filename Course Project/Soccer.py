# Libraries
# import pygame
import sys
import time
import tkinter as tk
from tkinter import *
from tkinter import ttk
from tkinter import messagebox, filedialog, scrolledtext
from tkinter import simpledialog


# start timer function, need to get it to display on the page
def starttimer(self, time, ball, p1, p2):
    # check that time is greater than 0
    if time >= 0:
        # get minutes and seconds on the current time
        mins, secs = divmod(time, 60)
        # format the time to be 2 digits
        timeformat = '{:02d}:{:02d}'.format(mins, secs)
        # update the timer label with the time
        self.timerlabel.config(text=timeformat)  # Update existing label
        self.gamescreen.after(1000,
                              lambda: starttimer(self, time - 1, ball, p1,
                                                 p2))  # Recursively call the function every 1000ms to update the time
    else:
        # time is up, check the scores and declare winner in checkScores
        self.timerlabel.config(text="Time's up!")  # Update existing label
        # call to checkScores
        checkScores(self, ball, p1, p2)
        return

    # checkScores function


def checkScores(self, ball, p1, p2):
    # if the home score is not equal to the away score, determine a winner
    if p1.getScore() != p2.getScore():
        # if the home score is greater than the away score, declare home the winner, and stop the ball
        if p1.getScore() > p2.getScore():
            self.declareWinner(ball, p1, p2)
            ball.stop()
        # if the away score is greate than the home score, declare away the winner, and stop the ball
        elif p2.getScore() > p1.getScore():
            self.declareWinner(ball, p1, p2)
            ball.stop()
    # otherwise it's a tie, and we need to go to overtime
    elif p1.getScore() == p2.getScore():
        # reset the ball, set overtime to true, and change the timer label to say overtime
        ball.reset()
        ball.setOvertime()
        self.timerlabel.config(text="")
        self.timelabel.config(text="Overtime!")


# Class for the ball will contain information of where to restart, when a goal is scored, and where to bounce off of
class Ball:
    # Ball constructor
    def __init__(self, x1, y1, x2, y2, canvas, Player1, Player2, homeL, awayL, Soccer):
        # get the coordinates of the ball, declare original values for resetting, and set the dx and dy values for movement
        self.x1 = x1
        self.y1 = y1
        self.x2 = x2
        self.y2 = y2
        self.original_values = [x1, y1, x2, y2]
        self.dx = 7
        self.dy = 0
        # determine the canvas to draw the ball, and draw the ball with the previously defined coordinates
        self.ballcanvas = canvas
        self.ball = self.ballcanvas.create_oval(self.x1, self.y1, self.x2, self.y2, fill='black', outline='white')
        # get the home and away labels, and set them to the name (default or user defined) and score (start at 0)
        self.home_score = homeL
        self.away_score = awayL
        self.home_score.config(text=Player1.getName() + ":" + str(0))
        self.away_score.config(text=Player2.getName() + ":" + str(0))

        # get the current players, and set overtime to false
        self.Home = Player1
        self.Away = Player2
        self.overtime = False
        self.Soccer = Soccer  # Store the Soccer instance for declaring the winner

        # change overtime to true if the game ends in a tie

    def setOvertime(self):
        self.overtime = True

        # move the ball

    def move(self):
        self.ballcanvas.move(self.ball, self.dx, self.dy)  # Moves the ball on canvas
        # Get the current position of the ball
        self.x1, self.y1, self.x2, self.y2 = self.ballcanvas.coords(self.ball)
        '''
        if(self.x1>920 and 240<self.y1<310):
            #Goal scored on right side
        '''
        # get the current positions of the home and away players
        HomePosition = self.Home.getPosition()
        AwayPosition = self.Away.getPosition()
        HomeDirection = self.Home.getDirection()
        AwayDirection = self.Away.getDirection()

        # if ball hits top boundary, change y direction
        if self.y1 <= 100:
            self.dy = -self.dy
        # if ball hits bottom boundary, change y direction
        if self.y2 >= 450:
            self.dy = -self.dy
        # if ball hits left boundary, change y direction
        if self.x1 <= 75 and (self.y1 < 240 or self.y1 > 310):
            self.dx = -self.dx
        # if the ball is in the left goal, add one to the score of the away team and reset the ball
        elif self.x2 < 60 and (self.y1 >= 240 and self.y2 <= 310):
            self.Away.addScore()
            print(self.Away.getScore())
            self.away_score.config(text=self.Away.getName() + ":" + str(self.Away.getScore()))
            self.reset()
            # if the goal was scored in overtime, stop the game and declare the away team the winner
            if (self.overtime == True):
                self.stop()
                self.Soccer.declareWinner(self, self.Home, self.Away)

        if (self.y1 == 240 and self.x2 == 955) or (self.y2 == 310 and self.x2 == 995):
            self.dy = -self.dy

        if (self.y1 == 240 and self.x1 == 60) or (self.y2 == 310 and self.x1 == 20):
            self.dy = -self.dy

        # if ball hits right boundary, change y direction
        if self.x2 >= 940 and (self.y2 < 240 or self.y2 > 310):
            self.dx = -self.dx
        # if the ball is in the right goal, add one to the score of the home team and reset the ball
        elif self.x1 > 940 and (self.y1 >= 240 and self.y2 <= 310):
            self.Home.addScore()
            self.home_score.config(text=self.Home.getName() + ":" + str(self.Home.getScore()))
            self.reset()
            # if the goal was scored in overtime, stop the game and declare the home team the winner
            if (self.overtime == True):
                self.stop()
                self.Soccer.declareWinner(self, self.Home, self.Away)

        # if ball hits home player, change x direction
        if self.x1 <= HomePosition[2] and self.x2 >= HomePosition[0] and self.y1 <= HomePosition[3] and self.y2 >= \
                HomePosition[1]:
            self.dx = -self.dx

            # if player is moving vertically at moment of contact it adds or takes away some angle from the ball depending on direction
            if self.Home.getDirection() > 0:
                if self.dy <= 9:  # cap for ball's angle
                    self.dy += 3
            elif self.Home.getDirection() < 0:
                if self.dy >= -9:  # cap for ball's angle
                    self.dy -= 3

        # if ball hits away player, change x direction
        if self.x1 <= AwayPosition[2] and self.x2 >= AwayPosition[0] and self.y1 <= AwayPosition[3] and self.y2 >= \
                AwayPosition[1]:
            self.dx = -self.dx

            # if player is moving vertically at moment of contact it adds or takes away some angle from the ball depending on direction
            if self.Away.getDirection() > 0:
                if self.dy <= 9:  # cap for ball's angle
                    self.dy += 3
            elif self.Away.getDirection() < 0:
                if self.dy >= -9:  # cap for ball's angle
                    self.dy -= 3

        # Repeats the movement every 25ms
        self.ballcanvas.after(25, self.move)
        # if ball goes into the net, destroy ball, add 1 to the proper score, and reset the ball
        # call the addScore function, pass in the player who scored (do we make player a class???)

    # stop ball function, used to stop the ball when a goal is scored or when the game ends
    def stop(self):
        # resets dx and dy, and gets current ball position
        self.dx = 0
        self.dy = 0
        self.x1, self.y1, self.x2, self.y2 = self.ballcanvas.coords(self.ball)

    # reset function used when a goal is scored or at the start of overtime
    def reset(self):
        # delete the old ball and create a new one
        self.ballcanvas.delete(self.ball)
        self.x1, self.y1, self.x2, self.y2 = self.original_values
        self.ball = self.ballcanvas.create_oval(self.x1, self.y1, self.x2, self.y2, fill='black', outline='white')
        self.dx = 7
        self.dy = 0
        

        return

    # destroy ball, used when a game ends in case the user wants to restart the game
    def destroy_ball(self):
        self.ballcanvas.delete(self.ball)


# ------HOMEPLAYER---------
class HomePlayer:
    def __init__(self, x1, y1, x2, y2, canvas, gamescreen, color):
        self.x1 = x1
        self.y1 = y1
        self.x2 = x2
        self.y2 = y2
        self.dx = 0
        self.dy = 0
        self.name = "Home team"
        self.home_score = 0
        self.Homecanvas = canvas
        self.gamescreen = gamescreen  # Store gamescreen for key bindings
        self.color = color

        self.home = self.Homecanvas.create_rectangle(self.x1, self.y1, self.x2, self.y2, fill=self.color,
                                                     outline='black')

        self.moving = False  # Movement flag


        # updated movement
        self.keys_held = set()
        self.gamescreen.bind("<KeyPress>", self.key_pressed)
        self.gamescreen.bind("<KeyRelease>", self.key_released)

    def changeName(self, name):
        self.name = name

    def getName(self):
        return self.name

    def changeColor(self, color):
        self.color = color

    def getColor(self):
        return self.color

    def getDirection(self):
        return self.dy

    def getXDirection(self):
        return self.dx

    def getPosition(self):
        return self.x1, self.y1, self.x2, self.y2

    def setScore(self):
        self.home_score = 0

    def addScore(self):  # player):
        self.home_score += 1

    def getScore(self):
        return self.home_score



    def key_pressed(self, event):
        self.keys_held.add(event.keysym.lower())
        self.update_movement()

    def key_released(self, event):
        self.keys_held.discard(event.keysym.lower())
        self.update_movement()

    def update_movement(self):

        self.dx = 0
        self.dy = 0

        if "w" in self.keys_held:
            self.dy = -4
        if "s" in self.keys_held:
            self.dy = 4
        if "a" in self.keys_held:
            self.dx = -4
        if "d" in self.keys_held:
            self.dx = 4

        if self.dx != 0 or self.dy != 0:
            if not self.moving:
                self.moving = True
                self.move_loop()
        else:
            self.moving = False

    def move_loop(self):  # moves player when key is held

        if self.moving:
            self.Homecanvas.move(self.home, self.dx, self.dy)  # Move player up
            self.x1, self.y1, self.x2, self.y2 = self.Homecanvas.coords(self.home)  # update position

            if self.y1 <= 100:  # if player hits top boundary, stop
                self.stop()
            if self.y2 >= 450:  # if player hits bottom boundary, stop
                self.stop()
            if self.x2 >= 505:  # if player hits midfield, stop
                self.stop()
            if self.x1 <= 75:  # if player hits left boundary, stop
                self.stop()

            self.Homecanvas.after(25, self.move_loop)  # Repeat every 25ms

    def stop(self, event):  # stops movement

        self.moving = False
        self.dx = 0
        self.dy = 0


# -------END HOMEPLAYER---------------
# ------AWAYPLAYER---------
class AwayPlayer:
    def __init__(self, x1, y1, x2, y2, canvas, gamescreen, color):
        self.x1 = x1
        self.y1 = y1
        self.x2 = x2
        self.y2 = y2
        self.dx = 0
        self.dy = 0
        self.name = "Away team"
        self.away_score = 0
        self.Awaycanvas = canvas
        self.gamescreen = gamescreen  # Store gamescreen for key bindings
        self.color = color

        self.away = self.Awaycanvas.create_rectangle(self.x1, self.y1, self.x2, self.y2, fill=self.color,
                                                     outline='black')

        self.moving = False  # Movement flag


        # updated movement
        self.keys_held = set()
        self.gamescreen.bind_all("<KeyPress>", self.key_pressed)
        self.gamescreen.bind_all("<KeyRelease>", self.key_released)

    def changeName(self, name):
        self.name = name

    def getName(self):
        return self.name

    def changeColor(self, color):
        self.color = color

    def getColor(self):
        return self.color

    def getDirection(self):
        return self.dy

    def getXDirection(self):
        return self.dx

    def setScore(self):
        self.away_score = 0

    def getPosition(self):
        return self.x1, self.y1, self.x2, self.y2

    def addScore(self):  # player):
        self.away_score += 1

    def getScore(self):
        return self.away_score


    def key_pressed(self, event):
        print("Pressed:", event.keysym)  # DEBUG PRINT
        self.keys_held.add(event.keysym)
        self.update_movement()

    def key_released(self, event):
        self.keys_held.discard(event.keysym)
        self.update_movement()

    def update_movement(self):
        self.dx = 0
        self.dy = 0

        if "Up" in self.keys_held:
            self.dy = -4
        if "Down" in self.keys_held:
            self.dy = 4
        if "Left" in self.keys_held:
            self.dx = -4
        if "Right" in self.keys_held:
            self.dx = 4

        if self.dx != 0 or self.dy != 0:
            if not self.moving:
                self.moving = True
                self.move_loop()
        else:
            self.moving = False

    def move_loop(self):  # moves player when key is held

        if self.moving:
            self.Awaycanvas.move(self.away, self.dx, self.dy)  # Move player up
            self.x1, self.y1, self.x2, self.y2 = self.Awaycanvas.coords(self.away)  # update position

            if self.y1 <= 100:  # if player hits top boundary, stop
                self.stop()
            if self.y2 >= 450:  # if player hits bottom boundary, stop
                self.stop()
            if self.x1 <= 510:  # if player hits midfield, stop
                self.stop()
            if self.x2 >= 940:  # if player hits right boundary, stop
                self.stop()

            self.Awaycanvas.after(25, self.move_loop)  # Repeat every 25ms

    def stop(self, event):  # stops movement

        self.moving = False
        self.dx = 0
        self.dy = 0


# -------END AWAYPLAYER---------------

class Soccer:
    def __init__(soccerself):
        soccerself.titleScreen = tk.Tk()
        soccerself.titleScreen.title("Soccer")
        soccerself.titleScreen.geometry("800x800")
        soccerself.titleScreen.configure(bg='black')
        soccerself.titleScreen.resizable(False, False)
        soccerself.home_name = "Home Team"
        soccerself.away_name = "Away Team"
        soccerself.home_color = 'blue'
        soccerself.away_color = 'red'

        # Title label
        soccerself.titlelabel = Label(soccerself.titleScreen, text='Soccer', fg='white', bg='black',
                                    font=('Microsoft YaHei UI Light', 23, 'bold'))
        soccerself.titlelabel.place(x=350, y=50)

        Button(soccerself.titleScreen, width=30, pady=7, text='Play', bg='black', fg='white', border=0, font=(40),
            command=soccerself.startscreen).place(x=225, y=134)
        Button(soccerself.titleScreen, width=39, pady=7, text='Settings', bg='black', fg='white', border=0, font=(40),
            command=soccerself.settingsScreen).place(x=175, y=234)
        Button(soccerself.titleScreen, width=30, pady=7, text='Exit', bg='black', fg='white', border=0, font=(40),
            command=exit).place(x=225, y=334)

        soccerself.titleScreen.mainloop()

    # Start the game
    def startscreen(soccerself):
        # Create the game screen
        soccerself.gamescreen = tk.Tk()
        soccerself.gamescreen.title("Soccer")
        soccerself.gamescreen.geometry("1000x500")
        soccerself.gamescreen.configure(bg='green')
        soccerself.gamescreen.resizable(False, False)

        # overtime label
        soccerself.overtimeLabel = Label(soccerself.gamescreen,
                                        text="With the score tied, you are now in Overtime!\nNext score wins!",
                                        fg='white', bg='green')
        # Canvas to draw
        soccerself.canvas = Canvas(soccerself.gamescreen, width=1000, height=500, bg='green')
        soccerself.canvas.pack()

        soccerself.canvas.focus_set()
        soccerself.canvas.focus_force()


        # Field declaration
        soccerself.canvas.create_oval(475, 245, 540, 305, fill='green', outline='white')
        soccerself.canvas.create_rectangle(505, 100, 510, 450, fill='white')
        soccerself.canvas.create_rectangle(60, 100, 75, 450, fill='white')
        soccerself.canvas.create_rectangle(940, 100, 955, 450, fill='white')
        soccerself.canvas.create_rectangle(60, 85, 955, 100, fill='white')
        soccerself.canvas.create_rectangle(60, 450, 955, 465, fill='white')

        # Create players
        soccerself.Player1 = HomePlayer(110, 255, 115, 295, soccerself.canvas, soccerself.gamescreen,
                                        soccerself.home_color)
        soccerself.Player2 = AwayPlayer(890, 255, 895, 295, soccerself.canvas, soccerself.gamescreen,
                                        soccerself.away_color)
        soccerself.Player1.setScore()
        soccerself.Player2.setScore()
        soccerself.Player1.changeName(soccerself.home_name)
        soccerself.Player2.changeName(soccerself.away_name)
        soccerself.Player1.changeColor(soccerself.home_color)
        soccerself.Player2.changeColor(soccerself.away_color)

        # Goals declaration
        soccerself.canvas.create_rectangle(955, 240, 995, 310, outline='white')
        soccerself.canvas.create_rectangle(60, 240, 20, 310, outline='white')

        # Time label declaration
        soccerself.timelabel = Label(soccerself.gamescreen, text='Time:', fg='white', bg='green',
                                    font=('Microsoft YaHei UI Light', 23, 'bold'))
        soccerself.timelabel.place(x=400, y=10)
        soccerself.timerlabel = Label(soccerself.gamescreen, text="", fg='white', bg='green',
                                    font=('Microsoft YaHei UI Light', 23, 'bold'))
        soccerself.timerlabel.place(x=500, y=10)

        # Home Score label declaration
        soccerself.homescorelabel = Label(soccerself.gamescreen,
                                        text=soccerself.Player1.getName() + ":" + str(soccerself.Player1.getScore()),
                                        fg='white', bg='green',
                                        font=('Microsoft YaHei UI Light', 23, 'bold'))
        soccerself.homescorelabel.place(x=50, y=10)

        # Away Score label declaration
        soccerself.awayscorelabel = Label(soccerself.gamescreen,
                                        text=soccerself.Player2.getName() + ":" + str(soccerself.Player2.getScore()),
                                        fg='white', bg='green',
                                        font=('Microsoft YaHei UI Light', 23, 'bold'))
        soccerself.awayscorelabel.place(x=700, y=10)

        # Ensure the window has focus to detect key presses
        soccerself.gamescreen.focus_force()

        soccerself.descriptionlabel = Label(soccerself.gamescreen,
                                            text="Player 1 is on the left side, and uses w, a, s, d to move\nPlayer 2 is on the right, and uses the arrow keys to move\n Press Start when you are ready to play",
                                            fg='white', bg='green')
        soccerself.descriptionlabel.place(x=350, y=250)

        soccerself.homeWinner = None
        soccerself.awayWinner = None
        soccerself.restart_button = None

        # Start button
        soccerself.start_button = Button(soccerself.gamescreen, width=30, pady=7, text='Start', bg='black', fg='white',
                                        border=0,
                                        font=(40),
                                        command=lambda: soccerself.startGame(soccerself.canvas))
        soccerself.start_button.place(x=340, y=200)
        # create ball

    def startGame(soccerself, canvas):
        soccerself.descriptionlabel.destroy()
        soccerself.start_button.destroy()

        if (soccerself.homeWinner != None):
            soccerself.homeWinner.destroy()
        if (soccerself.awayWinner != None):
            soccerself.awayWinner.destroy()
        if (soccerself.restart_button != None):
            soccerself.restart_button.destroy()

        soccerself.timelabel.config(text="Time:")
        ball = Ball(501, 270, 511, 280, canvas, soccerself.Player1, soccerself.Player2, soccerself.homescorelabel,
                    soccerself.awayscorelabel, soccerself)
        ball.move()
        starttimer(soccerself, 60, ball, soccerself.Player1, soccerself.Player2)  # Start the timer with 60 seconds

    def updateScore(soccerself):
        soccerself.homescorelabel.config(text=soccerself.Player1.getName() + ":" + str(soccerself.Player1.getScore()))
        soccerself.awayscorelabel.config(text=soccerself.Player2.getName() + ":" + str(soccerself.Player2.getScore()))

    def declareWinner(soccerself, ball, p1, p2):
        ball.destroy_ball()
        del ball
        if p1.getScore() > p2.getScore():
            soccerself.homeWinner = Label(soccerself.gamescreen, text=p1.getName() + " wins!", fg='white', bg='green',
                                        font=('Microsoft YaHei UI Light', 23, 'bold'))
            soccerself.homeWinner.place(x=400, y=200)
        elif p2.getScore() > p1.getScore():
            soccerself.awayWinner = Label(soccerself.gamescreen, text=p2.getName() + " wins!", fg='white', bg='green',
                                        font=('Microsoft YaHei UI Light', 23, 'bold'))
            soccerself.awayWinner.place(x=400, y=200)
        soccerself.restart_button = Button(soccerself.gamescreen, width=30, pady=7, text='Restart?', bg='black',
                                        fg='white', border=0,
                                        font=(40),
                                        command=lambda: soccerself.startGame(soccerself.canvas))
        soccerself.restart_button.place(x=340, y=300)

    # Let users change names of players, maybe at one point the color too?

    def settingsScreen(self):
        self.settingsScreen = tk.Tk()
        self.settingsScreen.title("Settings")
        self.settingsScreen.geometry("800x800")
        self.settingsScreen.configure(bg='black')
        self.settingsScreen.resizable(False, False)

        # Heading
        self.home_heading = Label(self.settingsScreen, text='Player 1 Name Change', fg='white', bg='black',
                                font=('Microsoft YaHei UI Light', 18, 'bold'))
        self.home_heading.place(x=50, y=5)

        # home team name entry (if none entered, it is defaulted to Home)
        self.home_entry = Entry(self.settingsScreen, width=25, fg='black', border=0, bg='white',
                                font=('Microsoft YaHei UI Light', 11))
        self.home_entry.place(x=30, y=80)
        self.home_entry.insert(0, 'Player 1')
        self.home_entry.bind('<FocusIn>', self.on_enter_homeuser)
        self.home_entry.bind('<FocusOut>')

        # Heading
        self.away_heading = Label(self.settingsScreen, text='Player 2 Name Change', fg='white', bg='black',
                                  font=('Microsoft YaHei UI Light', 18, 'bold'))
        self.away_heading.place(x=350, y=5)

        # home team name entry (if none entered, it is defaulted to Home)
        self.away_entry = Entry(self.settingsScreen, width=25, fg='black', border=0, bg='white',
                                font=('Microsoft YaHei UI Light', 11))
        self.away_entry.place(x=400, y=80)
        self.away_entry.insert(0, 'Player 2')
        self.away_entry.bind('<FocusIn>', self.on_enter_awayuser)
        self.away_entry.bind('<FocusOut>')

        self.colors = ['red', 'blue', 'white', 'yellow', 'purple', 'orange', 'black', 'pink', 'brown', 'grey']

        self.home_heading2 = Label(self.settingsScreen, text='Player 1 Color Change', fg='white', bg='black',
                                   font=('Microsoft YaHei UI Light', 18, 'bold'))
        self.home_heading2.place(x=40, y=125)
        self.home_color_box = ttk.Combobox(self.settingsScreen, values=self.colors, width=22)
        self.home_color_box.place(x=30, y=175)

        self.away_heading2 = Label(self.settingsScreen, text='Player 2 Color Change', fg='white', bg='black',
                                font=('Microsoft YaHei UI Light', 18, 'bold'))
        self.away_heading2.place(x=375, y=125)
        self.away_color_box = ttk.Combobox(self.settingsScreen, values=self.colors, width=22)
        self.away_color_box.place(x=400, y=175)

        self.submit_button = Button(self.settingsScreen, width=20, pady=7, text='Submit', bg='black', fg='white',
                                    border=0, font=(40),
                                    command=lambda: self.getNames())
        self.submit_button.place(x=250, y=250)

        # ---------USER-----------------#

    def on_enter_homeuser(self, e):
        self.home_entry.delete(0, 'end')

    def on_enter_awayuser(self, e):
        self.away_entry.delete(0, 'end')

    def getNames(self):
        self.home_name = self.home_entry.get()
        self.away_name = self.away_entry.get()
        self.home_color = self.home_color_box.get()
        self.away_color = self.away_color_box.get()
        if self.away_name == '':
            self.away_entry.delete(0, 'end')
            self.away_entry.insert(0, 'Player 2')
            self.away_name = 'Away Team'
        else:
            self.away_entry.delete(0, 'end')
            self.away_entry.insert(0, 'Player 2')
        if self.home_name == '':
            self.home_entry.delete(0, 'end')
            self.home_entry.insert(0, 'Player 1')
            self.home_name = 'Home Team'
        else:
            self.home_entry.delete(0, 'end')
            self.home_entry.insert(0, 'Player 1')
        if self.home_name == self.away_name:
            messagebox.showerror("Error", "Same names, default will be assigned")
            self.home_entry.delete(0, 'end')
            self.home_entry.insert(0, 'Player 1')
            self.away_entry.delete(0, 'end')
            self.away_entry.insert(0, 'Player 2')
            self.home_name = 'Home Team'
            self.away_name = 'Away Team'
            if self.home_color == self.away_color:
                self.home_color = 'blue'
                self.away_color = 'red'
        if self.home_color == '':
            self.home_color = 'blue'
        if self.away_color == '':
            self.away_color = 'red'
        if self.home_color == self.away_color:
            messagebox.showerror("Error", "Same colors, default will be assigned")
            self.home_color = 'blue'
            self.away_color = 'red'
        else:
            self.home_color = self.home_color
            self.away_color = self.away_color
        self.settingsScreen.destroy()

    # ===========================MAIN======================================#


if __name__ == "__main__":
    game = Soccer()
    # =====================================================================#