import sys

import random #python libraries used in the program
import time
import tkinter as tk

window = tk.Tk() #Creates a window for the game
window.attributes("-fullscreen", True) #Sets the window to fullscreen
width = window.winfo_screenwidth() #Gets the width of the screen
height = window.winfo_screenheight() #Gets the height of the screen
window.bind("<Escape>", lambda e: window.destroy()) #Allows the player to exit the game by pressing the escape key
window.bind("<F11>", lambda e: window.attributes("-fullscreen", not window.attributes("-fullscreen"))) #Allows the player to toggle fullscreen mode by pressing the F11 key
title = tk.Label(window, text="CITY MAXIMISER", font =("Retro Gaming", 50), fg="white", bg="black") #Creates a title for the game
start = tk.Button(window, text="Start Game", font =("Retro Gaming", 30), fg="white", bg="black", command=lambda: main()) #Creates a button to start the game
exit = tk.Button(window, text="Exit", font =("Retro Gaming", 30), fg = "white", bg="black", command=lambda: sys.exit()) #Creates a button to exit the game
title.pack(pady=50) #Packs the title into the window
start.pack(pady=20) #Packs the start button into the window
exit.pack(pady=20) #Packs the exit button into the window
grid_button = tk.Button(window, text=".", font = ("Retro Gaming", 30), fg = "white", bg="black", command=lambda: City.grid_render()) #Creates a button to view the grid
grid_button.pack(pady=20) #Packs the grid button into the window


class District:
    def __init__(self, name, symbol, cost, upkeep, base_score): #Base attributes of the district
        self.name = name #Name of the district eg. residential, commericial
        self.symbol = symbol #Letter symbol representing the district
        self.cost = cost #Cost of placing the district onto the map
        self.upkeep = upkeep #cost of maintaining (residential and recreational only)
        self.base_score = base_score #Score that it would provide to the total
    def get_details(self):  #Prints detail and attributes of the district
        return f"District Name: {self.name}, Symbol: {self.symbol}, Cost: {self.cost}, Upkeep: {self.upkeep}, Base Score: {self.base_score}"

class Residential(District): #Residential subclass
    def __init__(self):
        super().__init__("Residential", "R", 100, 50, 10) #inherits attributes of the district template
        self.population = 50 #provides a population score which contributes to the total, also is needed for placing other stuff
    def get_details(self):
        return f"{super().get_details()}"
    def calculate_bonus(self, nearby): #Calculates the bonus score for residential districts based on neighbouring districts
        bonus = 0
        for district in nearby:
            if district == 'P':
                bonus += 10 #Commercial districts provide a bonus of 10
            elif district == 'I':
                bonus -= 10 #Industrial districts provide a penalty of -10
            elif district == 'C':
                bonus += 3 #Commercial districts provide a bonus of 3
        return bonus
class Commercial(District): #Commercial subclass
    def __init__(self):
        super().__init__("Commercial", "C", 200, 100, 5) #inherits attributes of the district template
        self.revenue = 75 #revenue per round
    def get_details(self):
        return f"{super().get_details()}"
      
class Industrial(District): #industrial subclass
    def __init__(self):
        super().__init__("Industrial", "I", 400, 200, 0) #inherits attributes of the district template
        self.revenue = 150 #Revenue per round
    def get_details(self):
        return f"{super().get_details()}"

class Recreational(District): #recreational subclass
    def __init__(self):
        super().__init__("Park", "P", 100, 25, 15) #inherits attributes of the district template
    def get_details(self):
        return f"{super().get_details()}"
    
class CityGrid: #Object representing the city grid
    def __init__(self, width, height, grid):
        self.width = width 
        self.height = height
        self.grid = grid 
        self.bonus = 0 # 2D list representing the city grid
    def grid_render(self): #Prints the grid in a readable format
        for row in self.grid:
            print(row)
    def is_empty(self, x, y): #Checks if a specific cell in the grid is empty or occupied
        if self.grid[y][x] == '.': #Checks for an empty cell at a specific coordinate
            return True
        else:
            return False
    def neighbour_list(self, x, y): #Calculates the neighbour districts for residential districts based on neighbouring districts
            nearby = []
            for i in range(-1, 2):
                for j in range(-1, 2):
                    if (i == 0 and j == 0) or (x + i < 0 or x + i >= self.width or y + j < 0 or y + j >= self.height):
                        continue
                    if abs(i) == abs(j):
                        continue
                    neighbour = self.grid[y + j][x + i]
                    if neighbour == 'C':
                        nearby.append('C')
                    elif neighbour == 'I':
                        nearby.append('I')
                    elif neighbour == 'P':
                        nearby.append('P')
            return nearby
    def total_upkeep(self): #Calculates the total upkeep cost of all districts on the grid
        total_upkeep = 0
        for row in self.grid:
            for cell in row:
                if cell == 'R':
                    total_upkeep += 5 #Residential districts have an upkeep cost of 5
                elif cell == 'C':
                    total_upkeep += 25 #Commercial districts have an upkeep cost of 25
                elif cell == 'I':
                    total_upkeep += 40 #Industrial districts have an upkeep cost of 40
                elif cell == 'P':
                    total_upkeep += 10 #Recreational districts have an upkeep cost of 10
        return total_upkeep

    def total_income(self): #Calculates the total income generated by all districts on the grid
        total_income = 0
        for row in self.grid:
            for cell in row:
                if cell == 'C':
                    total_income += 100 #Commercial districts generate an income of 100
                elif cell == 'I':
                    total_income += 300 #Industrial districts generate an income of 300
        return total_income
class GameEngine:
    def __init__(self, budget, turn, total_score, root):
        self.budget = budget #Initial budget for the player
        self.turn = turn #Number of turns the player has
        self.total_score = total_score #Total score of the player
    
    def end_turn(self, grid): #Ends the turn and updates the budget and score
        self.turn -= 1
        self.budget -= CityGrid.total_upkeep(grid) #Subtracts the total upkeep cost from the budget at the end of each turn
        self.budget += CityGrid.total_income(grid) #Adds the total income to the budget at the end of each turn
        self.total_score += 5 #Adds 5 to the total score at the end of each turn
    def district_draft(self):#Method that choses 2 of the 4 districts randomly for the player to choose from
        districts = [Residential(), Commercial(), Industrial(), Recreational()]
        return random.sample(districts, 2) #Randomly selects 2 districts from the list of 4
class CityGame:
    def __init__(self, root):
        self.root = root
        self.city = CityGrid(5, 5, grid)
        self.game = GameEngine(1000, 25, 0, root)
        self.current_draft = []
        self.selected_index = None
    def select_district(self, index):
        self.selected_index = index
        self.selected_index_label.config(text=f"Selected District: {self.current_draft[index].name}")
        if index ==0:
            self.draft_button0.config(bg="lightgreen")
            self.draft_button1.config(bg="SystemButtonFace")
        else:
            self.draft_button1.config(bg="lightgreen")
            self.draft_button0.config(bg="SystemButtonFace")
    def create_widgets(self):
        self.title = tk.Label(self.root, text="CITY MAXIMISER", font=("Retro Gaming", 50), fg="white", bg="black")
        self.title.pack(pady=50)
        self.start_button = tk.Button(self.root, text="Start Game", font=("Retro Gaming", 30), fg="white", bg="black", command=self.start_game)
        self.start_button.pack(pady=20)
        self.exit_button = tk.Button(self.root, text="Exit", font=("Retro Gaming", 30), fg="white", bg="black", command=self.root.destroy)
        self.exit_button.pack(pady=20)
        window.title("City Maximiser") #Sets the title of the window
        window. geometry(f"{width}x{height}") #Sets the size of the window to the size of the screen
        grid_frame = tk.Frame(window, bg="black") #Creates a frame for the grid
        grid_frame.pack(pady=20, padx=20) #Packs the grid frame into the window
        buttons = [] #Creates a list to hold the buttons for the grid
        for y in range(5):
            row = []
            for x in range(5):
                button = tk.Button(
                    grid_frame,
                    text=".",
                    width = 6,
                    height = 3,
                    command=lambda x=x, y=y: self.place_district(x, y)
                )
                row.append(button)
            buttons.append(row)
        self.draft_frame = tk.Frame(window, bg="black") #Creates a frame for the district draft
        self.draft_frame.pack(pady=20, padx=20) #Packs the draft frame into the window
        self.draft_button0 = tk.Button(
            self.draft_frame,
            text="First Choice"
            font =("Retro Gaming", 20),
            width=20,
            command=lambda: self.select_district(0)
        )
        self.draft_button0.pack(side=tk.LEFT,row=0,column=0, padx=10)

        self.draft_button1 = tk.Button(
            self.draft_frame,
            text="Second Choice",
            font=("Retro Gaming", 20),
            width=20,
            command=lambda: self.select_district(1)
        )
        self.draft_button1.pack(side=tk.RIGHT, row=0, column=1, padx=10)
    def start_next_turn(self):
        self.current_draft = self.game.district_draft()
        district0=self.current_draft[0]
        district1=self.current_draft[1]
        self.draft_button0.config(text=f"{district0.name}\nCost: {district0.cost}\nUpkeep: {district0.upkeep}\nBase Score: {district0.base_score}")
        self.draft_button1.config(text=f"{district1.name}\nCost: {district1.cost}\nUpkeep: {district1.upkeep}\nBase Score: {district1.base_score}")
        self.selected_index = None
        self.draft_button0.config(bg="SystemButtonFace")
        self.draft_button1.config(bg="SystemButtonFace")
    def place_district(self,x,y):
        distrcts = self.game.district_draft()
         #Randomly chooses one of the two districts to place
        if self.city.is_empty(x, y):
