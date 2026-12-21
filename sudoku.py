# Sudoku Player and Checker - TC1038 Project D
# Abryl Zoe Millán Hernández 
# Elisa Mercandetti Hernández 

import math
import random

def load_puzzle(path):
    # Nine lines of nine digits (0 = blank) -> 9x9 matrix of int; [] if the format is wrong
    board = []                      # the board
    f = open(path)                  # opens the file whose name arrives in "path"
    for line in f.readlines():      # goes through the file line by line
        line = line.strip()         # removes spaces and the invisible line break
        if line != "":              # ignores empty lines (for example, an extra Enter at the end)
            # Validation: the line must have 9 characters and all must be digits
            if len(line) != 9 or not line.isdigit():
                f.close()           # closes the file
                return []           # empty list = "wrong format" signal
            row = []                # a row is built here
            for ch in line:         # goes through each character of the line: "5", "3", "0"...
                row.append(int(ch)) # converts the text "5" into the number 5 and adds it to the row
            board.append(row)       # adds the finished row to the board
    f.close()                       # closes the file
    # Final validation: there must be exactly 9 rows
    if len(board) != 9:
        return []                   # if not, the file is wrong
    return board                    # all good: returns the board

def copy_board(board):
    # Creates a copy of the board so the original is not lost
    result = []                    # new, empty board
    for row in board:              # goes through each row of the original board
        result.append(row[:])      # row[:] creates a NEW copy of that row and adds it
    return result                  # returns the complete copy

def display_board(board):
    # Board text with labels 1-9 and 3x3 separators; blanks shown as dots
    line = "  +-------+-------+-------+\n"     # horizontal separator line
    text = "    1 2 3   4 5 6   7 8 9\n"     # column numbers (written only once, outside the for)
    for r in range(9):
        if r % 3 == 0:                       # rows 0, 3 and 6: start of each block
            text = text + line
        text = text + str(r + 1) + " | "     # row number for the user (1-9)
        for c in range(9):
            if board[r][c] == 0:
                text = text + ". "           # empty cell shown as a dot
            else:
                text = text + str(board[r][c]) + " "
            if c % 3 == 2:                   # columns 2, 5 and 8: end of each block
                text = text + "| "
        text = text.rstrip() + "\n"          # removes extra spaces and goes to the next line
    return text + line.rstrip()              # adds the last separator line

def count_empty(board):
    # Counts how many empty cells (with 0) the board has
    count = 0
    for r in range(len(board)):              # goes through all the rows
        for c in range(len(board[r])):       # goes through all the columns
            if board[r][c] == 0:             # if the cell is empty
                count = count + 1
    return count

def read_numbers(text, how_many):
    # Converts the user input text, like "3 4 7", into the list [3, 4, 7].
    # Checks that there are exactly how_many numbers (we set this value) and that all are from 1 to 9.
    # It is a function because we use it in 2 places (place and erase).
    # If something is wrong, it returns [] (the error signal, same as load_puzzle).
    parts = text.split()          # splits the text by spaces: "3 4 7" -> ["3", "4", "7"]
    if len(parts) != how_many:
        return []
    numbers = []                  # the values will be stored here as numbers
    for p in parts:               # checks each piece: "3", then "4", then "7"
        if not p.isdigit() or int(p) < 1 or int(p) > 9:
            return []
        numbers.append(int(p))    # converts "3" into 3 and stores it
    return numbers                # all good: returns the list, for example [3, 4, 7]

def check_row(board, row, value):
    # Returns True if value is already in that row, or False if it is not.
    for c in range(len(board[row])):   # goes through the columns of the row (len of one row = number of columns)
        if board[row][c] == value:     # the row stays fixed and the column changes
            return True
    return False                       # outside the for: only after checking every cell

def check_column(board, column, value):
    # Returns True if value is already in that column, or False if it is not.
    for r in range(len(board)):           # goes through the rows (len of the board = number of rows)
        if board[r][column] == value:     # the column stays FIXED and the row changes
            return True
    return False

def box_size(board):
    # Returns the side length of each box (3 for a 9x9 board), or 0 if the board is not valid.
    # It is the square root of the number of rows, because 3 x 3 = 9.
    # We use it so the code still works if the board size changes.
    rows = len(board)                   # how many rows the board has (9)
    size = int(math.sqrt(rows))         # int because math.sqrt returns 3.0
    if size * size != rows:             # e.g. 10 rows gives size 3, but 3 x 3 != 10, so the board is wrong
        return 0
    for row in board:
        if len(row) != rows:            # does each row have as many cells as there are rows?
            return 0                    # if not, the board is not square -> error
    return size

def check_box(board, row, column, value):
    # Returns True if value is already in the box that contains (row, column), otherwise False.
    # It does not change the board.
    size = box_size(board)
    start_row = (row // size) * size     # first row of the box (0, 3 or 6)
    start_col = (column // size) * size  # first column of the box (0, 3 or 6)
    for r in range(start_row, start_row + size):       # goes through the rows of the box
        for c in range(start_col, start_col + size):   # goes through the columns of the box
            if board[r][c] == value:                   # is the value already in the box?
                return True
    return False

def place_number(board, original, row, col, value):
    # Places the number if the move is valid.
    # Returns "" if everything went well, or a message explaining why it could not be placed.
    if original[row][col] != 0:                     # 1. Is it a fixed cell?
        return "That cell is fixed"
    if check_row(board, row, value) == True:        # 2. Is the value already in that row?
        return "The value " + str(value) + " is already in row " + str(row + 1)
    if check_column(board, col, value) == True:     # 3. Is the value already in that column?
        return "The value " + str(value) + " is already in column " + str(col + 1)
    if check_box(board, row, col, value) == True:   # 4. Is the value already in that box?
        size = box_size(board)
        return "The value " + str(value) + " is already in the " + str(size) + "x" + str(size) + " box"
    board[row][col] = value                         # passed every check: now the number is placed
    return ""

def erase_number(board, original, row, col):
    # Erases a player-editable cell; returns "" on success or a rejection reason.
    # 1. Is the position inside the board? (positions go from 0 to 8 and len gives 9, so we use >=)
    if row < 0 or row >= len(board) or col < 0 or col >= len(board):
        return "Position out of the board"
    if original[row][col] != 0:          # 2. Is it a fixed cell?
        return "That cell is fixed"
    if board[row][col] == 0:             # 3. Is the cell already empty?
        return "That cell is already empty"
    board[row][col] = 0                  # erases by writing 0 (0 = empty)
    return ""

def save_progress(path, board):
    # Saves the board in a file with the same format as sudoku.txt:
    # 9 lines of 9 digits, without spaces (0 = empty cell).
    f = open(path, "w")                   # opens to write; creates the file if it does not exist
    for row in board:                     # goes through each row of the board
        text = ""                         # empty text to build that row
        for value in row:                 # goes through each number of the row
            text = text + str(value)      # converts it to text and appends it
        f.write(text + "\n")              # writes the row and a line break
    f.close()                             # closes the file

def load_progress(path):
    # Reads the saved game; returns [] if the file does not exist or is wrong.
    try:
        return load_puzzle(path)          # tries to read it with load_puzzle
    except FileNotFoundError:
        return []                         # if it does not exist, returns the error signal
    
def merge_progress(original, progress):
    # Creates a new board where the fixed clues of original win over the saved progress.
    # Cells that are not fixed take the value from progress (if it is valid, from 0 to 9).
    # It does not change original.
    result = []                                    # new, empty board
    for r in range(len(original)):                 # 1) goes through the rows
        row = []                                   # new row
        for c in range(len(original[r])):          #    goes through the columns (81 cells in total)
            if original[r][c] != 0:                # 2) is it a fixed clue?
                row.append(original[r][c])         #    yes -> the original value always wins
            elif 0 <= progress[r][c] <= 9:         # 3) not fixed -> is the saved value valid?
                row.append(progress[r][c])         #    yes -> uses the saved move
            else:
                row.append(0)                      #    no -> leaves it empty to be safe
        result.append(row)                         # adds the finished row to the new board
    return result                                  # 4) returns the new board (original did not change)

def suggest_random_blank(board):
    # Returns [row, col] of a random empty cell (0), or [] if the board is full. It does not change the board.
    empty = []                                  # 1) list where the empty cells are stored
    for r in range(len(board)):                 #    goes through the rows
        for c in range(len(board[r])):          #    goes through the columns
            if board[r][c] == 0:                #    is the cell empty?
                empty.append([r, c])            #    yes -> stores its position, for example [0, 2]
    if empty == []:                             # 2) were there no empty cells?
        return []                               #    the board is full -> "none" signal
    return random.choice(empty)                 # 3) picks a random position from the list

def print_authors():
    # Shows the names and registration numbers of the authors
    print("Authors:")
    print("Abryl Zoe Millán Hernández - A01829413")
    print("Elisa Mercandetti Hernández - A01664978")

def main():
    try:
        grid = load_puzzle("sudoku.txt")   # reads the original puzzle
    except FileNotFoundError:
        grid = []                          # protects the program if sudoku.txt does not exist
    if grid == []:
        print("Error: could not read sudoku.txt")
        return

    original = copy_board(grid)            # fixed clues, they never change

    # Asks whether to continue the saved game; if there is none, the original board is used
    answer = input("Load saved game? (yes/no): ")
    if answer.strip().lower() == "yes":    # .strip removes spaces and .lower converts to lowercase
        progress = load_progress("progress.txt")
        if progress == []:
            print("Could not load progress.txt, using the original puzzle")
        else:
            grid = merge_progress(original, progress)

    option = ""                            # stores the option the user chooses

    while option != "0":
        if count_empty(grid) == 0:                      # are there no empty cells left?
            print(display_board(grid))                  # shows the solved board
            print("Congratulations! You solved the Sudoku!")
            break                                       # exits the while and ends the program

        print(display_board(grid))
        print("Empty cells:", count_empty(grid))

        print("1. Place number")
        print("2. Erase number")
        print("3. Save game")
        print("4. Load saved game")
        print("5. Suggest random empty cell")
        print("6. Print authors")
        print("0. Exit program")

        option = input("Option: ")

        if option == "1":
            text = input("Row column value (1-9), e.g. 3 4 7: ")
            nums = read_numbers(text, 3)   # converts the text into a list of 3 numbers
            if nums == []:
                print("Invalid input: enter three numbers from 1 to 9")
            else:
                r = nums[0] - 1            # minus one because Python counts from 0
                c = nums[1] - 1
                v = nums[2]                # no -1 because it is the number placed on the board

                msg = place_number(grid, original, r, c, v)   # validates the move and places it if valid
                if msg != "":
                    print("Rejected: " + msg)
                else:
                    print("Number placed")
        elif option == "2":
            text = input("Row column (1-9): ")
            nums = read_numbers(text, 2)   # only 2 numbers: row and column
            if nums == []:
                print("Invalid input: enter two numbers from 1 to 9")
            else:
                r = nums[0] - 1
                c = nums[1] - 1
                msg = erase_number(grid, original, r, c)
                if msg != "":
                    print("Rejected:", msg)
                else:
                    print("Number erased")
        elif option == "3":
            save_progress("progress.txt", grid)
            print("Game saved")
        elif option == "4":
            print("Remember: unsaved moves will be lost!")
            answer = input("Load saved game anyway? (yes/no): ")
            if answer.strip().lower() == "yes":   # .strip removes spaces and .lower converts to lowercase
                progress = load_progress("progress.txt")
                if progress == []:
                    print("Could not load progress.txt")
                else:
                    grid = merge_progress(original, progress)
                    print("Game loaded")
        elif option == "5":
            cell = suggest_random_blank(grid)       # asks for a random empty cell
            if cell == []:
                print("No empty cells left")        # the board is full
            else:
                print("Try row", cell[0] + 1, "column", cell[1] + 1)   # +1 for the user
        elif option == "6":
            print_authors()
        elif option == "0":
            print("Goodbye!")
        else:
            print("Invalid option")
        if option != "0":
            input("Press Enter to continue...")    # so the user can read the message before the next move

if __name__ == "__main__":
    main()
