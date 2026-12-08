# MSE Utilities Package
This python script is a giant package of utilities that can be useful for interfacing with mse files.

## Requirements
Just Python! Download it from the web!

## Ready-to-use files

Just type `python <pythonFileName>.py` in the command line along with the desired flags.

Use `-h` to see flags!

### mseCombiner

Combines multiple mse files found in a folder, based on a template.

Flags: 
`-h` `--help`: help options, aka what you are reading now.
`-t=<path>` `--template=<path>`: Template file. Reminder this will not be combined; it is just the template for set info. REQUIRED
`-p=<path>` `--path=<path>`: Path of the folder containing all the sets to combine. REQUIRED


### santaPrepper
******NOTE: The top line of the Santa prepper is the expected setfile name start. Change it to match the event!!!!!!!!

Prepares the files in the way of Santa (or Satan). This is...

1. Adding in "For Recipient" above artist credit
2. Adding in the Santa with designer credit mechanics wrench
3. Replacing artist credits of "for santa/satan" with the designer name
4. removing card numbering. 
5. SATAN box on the bottom right (satan-specific)

Flags: 
`-h` `--help`: help options, aka what you are reading now.
`-n` `--satan`: run satan version instead. The main thing is just scanning for "art by Satan" and filling in the vorthos box.
`-p <path>` `--path=<path>`: Path to either an individual set file or a folder containing sets that all need to be santa-ified. REQUIRED
`-c <path>` `--csv=<path>`: Path to the CSV specifying Santa+Recipient pairs. To get the CSV downloaded, go to sheets and click file-->download-->csv. REQUIRED

*** DO NOT PUT THE CSV IN THE INPUT FOLDER ***


## Functions of Note in the Code

### combineMseFiles() 

Takes a folder full of mse files, along with a template that it grabs set info from (like set symbol, numbering, etc) as inputs and sticks them all together. Be wary that it doesn't want any mse-set.bak or other files in the input folder!

### decompress()

The core of the mseManipulator; it takes a `.mse-set` file and automatically unzips it. Fun fact: `mse-set` files are just zips that have been renamed!

### getFromSetFile()

Generic bit of code that fetches segments from the `set` file. You really need to know what you are looking for to use this.

### getCardArray()

Creates a 2d array, with each card being its own array of strings. Note that each line from the `set` file is ripped out, including tabs and new lines. Dictionaries were avoided because of the many, many potential frame types.

### getCards()

The less-useful-but-still-useful brother of `getCardArray()`; it creates a 1d array with just all the lines from the card block. Great for quick-and-dirty replacing strings.


### getSetFileData()

gets all the essentially set-wide data, like default frame settings and card numberings and whatnot. Some stuff goes at the top of the `set` file and some at the bottom, so this returns a tuple of (`topInfo`, `bottomInfo`).

### zipMseSet()

Got a set folder you are done manipulating? Just use this to zip it up back into a `.mse-set`.

### deleteSetFolder()

Mostly a helper for keeping unzipped stuffs clean; note that this is mostly just a generic "delete all the things in a directory and then said directory" so be careful.

## Notes

I have only tested this with the most recent version of MSE. so if it is broken, go bug Piguy on discord.
Also a reminder that none of the cards in there should be copied over.

If you are getting some things complaining, make sure you have the most recent MSE. 

If things still complain, try opening up and re-saving the mse files.

Contact `Piguy_` in the Magic Set Editor discord if you have any questions. If you don't know him, how did you get this code?