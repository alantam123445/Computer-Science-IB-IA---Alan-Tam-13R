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
exit = tk.Button(window, text="Exit", font = ("Retro Gaming", 30, fg = "white", bg="black", command=lambda: sys.exit()) #Creates a button to exit the game,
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
    def create_widgets(self):
        self.title = tk.Label(self.root, text="CITY MAXIMISER", font=("Retro Gaming", 50), fg="white", bg="black")
        self.title.pack(pady=50)
        self.start_button = tk.Button(self.root, text="Start Game", font=("Retro Gaming", 30), fg="white", bg="black", command=self.start_game)
        self.start_button.pack(pady=20)
        self.exit_button = tk.Button(self.root, text="Exit", font=("Retro Gaming", 30), fg="white", bg="black", command=self.root.destroy)
        self.exit_button.pack(pady=20)
    def choose_district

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
            width = 6
            height = 3,
            command=lambda x=x, y=y: self.place_district(x, y)
        )
        row.append(button)
    buttons.append(row)

City = CityGrid(5, 5, grid)
Game = GameEngine(1000, 25, 0, window)

def main(): #Main function that runs the game
    print("Welcome to City Maximiser!\nYour goal is to build a city and maximise your score.\nYou have a budget of 1000 and 25 turns to build your city.\nEach district has a cost and upkeep, and will provide a base score.\nResidential districts will also provide a bonus score based on neighbouring districts.\nGood luck!")
    time.sleep(5) #Introduction messages + time delay to allow the player to read the messages
    print("You will be presented with 2 districts to choose from each turn.\nYou can place the district on the grid by entering the x and y coordinates of the cell you want to place it in.\nYou can also choose to skip your turn and not place a district.\nThe game will end when you run out of turns or budget.\nEach successful turn will add 5 points to your total score!")
    time.sleep(5)
    print("Let's begin!")
    time.sleep(2)
    while Game.turn > 0 and Game.budget > 0: #While loop to create the gameplay loop
        print("\nCurrent City Grid:\n") #displays the current state of the grid in the game
        City.grid_render()
        print(f"Turn: {Game.turn}, Budget: {Game.budget}, Total Score: {Game.total_score}") #Display the current state of the player's budget
        time.sleep(2)
        print("Choosing random districts...") 
        districts = Game.district_draft() #Randomly chooses 2 districts
        time.sleep(2)
        print("You have been presented with the following districts:\n")
        for i, district in enumerate(districts): #Prints the details of the districts that have been randomly chosen for the player to choose from
            print(f"{i}. {district.get_details()}")
        choice = input("Choose the district to be placed (0 or 1): ") #makes the player choose 0 or 1 to place
        time.sleep(1)
        if 100 > Game.budget: #Checks if the player has enough budget to place a district
            if City.total_income() == 0: #Checks if the player has any income to maintain the budget
                print("You do not have any income to maintain the budget. Game Over!")
                break
            else:
                print("You do not have enough budget to place any districts. Please skip your turn.")
                time.sleep(2)
                Game.end_turn(City) #Ends the turn and updates the budget and score
        else:
            if choice == "0":
                print("Choose a location to place the district (x, y):")
                time.sleep(1)
                x = int(input("Enter the x coordinate (0-4): "))
                time.sleep(1)
                y = int(input("Enter the y coordinate (0-4): "))
                if x < 0 or x > 4 or y < 0 or y > 4: #Checks the valid state of the coordinates
                    print("Invalid coordinates. Please choose coordinates between 0 and 4.")
                
                elif City.is_empty(x, y) == False: #checks if the cell is empty
                        print("That cell is already occupied. Please choose another cell.")
                else:
                    if districts[0].cost > Game.budget: #checks the budget of the player
                            print("You do not have enough budget to place this district. Please choose another district.")
                    else:
                        if x < 0 or x > 4 or y < 0 or y > 4: #Checks the valid state of the coordinates
                                print("Invalid coordinates. Please choose coordinates between 0 and 4.")
                        else:
                            City.grid[y][x] = districts[0].symbol
                            Game.budget -= districts[0].cost
                            if isinstance(districts[0], Residential): #Calculates the bonus score if it is residential district
                                nearby = City.neighbour_list(x,y)
                                bonus = districts[0].calculate_bonus(nearby)
                                Game.total_score += districts[0].base_score + bonus
                            else:
                                Game.total_score += districts[0].base_score
                            time.sleep(3)
                            Game.end_turn(City) #Ends the turn and updates the budget and score
            elif choice == "1":
                print("Choose a location to place the district (x, y):")
                time.sleep(1)
                x = int(input("Enter the x coordinate (0-4): "))
                time.sleep(1)
                y = int(input("Enter the y coordinate (0-4): "))
                if x < 0 or x > 4 or y < 0 or y > 4:
                    print("Invalid coordinates. Please choose coordinates between 0 and 4.")
                elif City.is_empty(x, y) == False:
                    print("That cell is already occupied. Please choose another cell.")
                else:
                    if districts[1].cost > Game.budget:
                        print("You do not have enough budget to place this district. Please choose another district.")
                    else:
                        if x < 0 or x > 4 or y < 0 or y > 4:
                            print("Invalid coordinates. Please choose coordinates between 0 and 4.")
                        else:
                            City.grid[y][x] = districts[1].symbol
                            Game.budget -= districts[1].cost
                            if isinstance(districts[1], Residential):
                                nearby = City.neighbour_list(x,y)
                                bonus = districts[1].calculate_bonus(nearby)
                                Game.total_score += districts[1].base_score + bonus
                            else:
                                Game.total_score += districts[1].base_score
                            time.sleep(3)
                            Game.end_turn(City) #Ends the turn and updates the budget and score
            else:
                print("Invalid choice. Please choose 0 or 1.")
            
    print("\nFinal City Grid:\n")
    City.grid_render()
    print("Game Over! You have run out of turns or budget.")
    print(f"Total Score: {Game.total_score}")
    print(f"Turns Played: {Game.turn}")

print("CITY MAXIMISER")
option = int(input("1. Start Game\n2. Exit\nChoose an option: ")) #Menu for the player to choose to start the game or exit
if option == 1:
    main() #Starts the game
elif option == 2:
    print("Exiting the game. Goodbye!")
    sys.exit() #Exits the game
