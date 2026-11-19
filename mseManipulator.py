import os
import zipfile
import shutil

PATH_TO_TEMP = "./"


######################
# 
# This file is essentially a library to be imported by other scripts.
# It contains a lot of functions that help you pick apart and manipulate MSE files in script form.
# If something is wrong, please contact Piguy
# 
# 
######################


### Decompresses the mse-file into a proper folder structure for further manipulation
# filepath: the path to the MSE file being extracted
# folderName: what to name the decompressed file. Defaults to filepath if none provided
# location: where to dump the extracted files. Defaults to `temp`
#
# returns -- path to the newly decompressed folder
def decompress(filepath, folderName=None, location=PATH_TO_TEMP):

    # Make sure we are grabbing an actual mse-set file
    if os.path.basename(filepath).split('/')[-1][-8:] != ".mse-set":
        raise OSError(f"file at filepath {filepath} is not a `.mse-set` file.")

    # Handle no name input
    if folderName == None:
        folderName = os.path.basename(filepath).split('/')[-1][:-8]

    retPath = os.path.join(location, folderName)

    # make the zip
    shutil.copy(filepath, retPath  + ".zip")

    # unzip it
    with zipfile.ZipFile(retPath + ".zip", 'r') as zip_ref:
        zip_ref.extractall(retPath)

    # clean up .zip file
    os.remove(PATH_TO_TEMP + folderName  + ".zip")

    return (retPath)


### Writes to the set file present in a folder
# pathToFolder: path to the folder of the unzipped set
# arr: array of strings to be written
#
# returns -- None
def appendToSetFile(pathToFolder, arr):
    f = open(os.path.join(pathToFolder, "set"), "a", encoding="utf-8")
    for i in arr:
        f.write(i)
    f.close()


### Creates a new file named `set`
# pathToFolder
#
# returns -- Nothing
def makeSetFile(pathToFolder):
    f = open(os.path.join(pathToFolder, "set"), "w", encoding="utf-8") 
    f.close()


### Pulls all the text from the set file between the indicators
# filepath: path to the file named "set" in an unzipped folder 
# startIndicator: string to look for to begin the block
# endIndicator: string to look for to end the block
#
# returns -- array of all the text between the indicators (start included, end excluded, like how arrays function)
def getFromSetFile(filepath, startIndicator="", endIndicator=""):
    return _getFromSetFile(filepath, startIndicator, endIndicator, False)

## Helper for recursion; stopper handles older version underscores
def _getFromSetFile(filepath, startIndicator="", endIndicator="", stopper=False):
    f = open(filepath, "r", encoding="utf-8")
    txt = f.readlines()
    f.close()

    startOfBlock = 0
    if startIndicator != "":
        startOfBlock = -1
        for i in range(len(txt)):
            if startIndicator == txt[i]:
                startOfBlock = i
                break

    endOfBlock = len(txt)
    if endIndicator != "":
        endOfBlock = -1
        for j in range(len(txt)):
            if endIndicator in txt[j]:
                endOfBlock = j
                break
    
    # could be from older versions; they didn't use underscores in "version_control" tag
    if startOfBlock == -1 or endOfBlock == -1:
        print("not found start nor end of card block... weird.")
        print("Try opening the set file anyways when done; it might work still if I'm good at debugging.")
        if not stopper:
            startIndicator = startIndicator.replace("_", " ")
            endIndicator = endIndicator.replace("_", " ")
            return _getFromSetFile(filepath, startIndicator, endIndicator, stopper=True)


    return txt[startOfBlock:endOfBlock]



### Gets all the file design data
# filepath: path to the file named "set" in an unzipped folder
#
# returns -- tuple of the top and bottom sections that define the mse-set file (all the data except cards)
def getSetFileData(filepath):
    return (getTopFileData(filepath), getBottomFileData(filepath))

### Gets all the data from the top of the set file; everything before the first card
# filepath: path to the file named "set" in an unzipped folder
#
# returns -- array of the text used to define the mse-set file template at the top of the file
def getTopFileData(filepath):
    return getFromSetFile(filepath, endIndicator="card:\n")

### Gets all the data from the end of the set file; everything after the last card
# filepath: path to the file named "set" in an unzipped folder
#
# returns -- array of the text used to define the mse-set file template at the bottom of the file
def getBottomFileData(filepath):
    return getFromSetFile(filepath, startIndicator="version_control:\n")

### Gets all the cards from set file
### less useful than getCardArray() if you plan on manipulating things
# filepath: path to the file named "set" in an unzipped folder
#
# returns -- array of all the cards in the set file body
def getCards(filepath):
    return getFromSetFile(filepath, startIndicator="card:\n", endIndicator="version_control:\n")

### Gets all the cards from set file
# filepath: path to the file named "set" in an unzipped folder
#
# returns -- 2d array where each card is its own 1d array
def getCardArray(filepath):
    output = []
    for str in getCards(filepath):
        # start of a new card
        if str == "card:\n":
            output.append([])

        # always append what we grab to the last "card" in our array
        output[-1].append(str)
    return output

### Reconstructs an `.mse-set` file out of an unzipped folder structure 
# pathToFolder: path to the unzipped folder
# outputPath: path of where to put the final `.mse-set` file
# outputName: name of the new file being created. Defaults to match the name of the inputted folder
# cleanUp: whether or not to delete the folder structure being zipped
# 
# returns -- path to the newly made `.mse-set`
def zipMseSet(pathToFolder, outputPath, outputName=None, deleteOrigFolder=True):
    # handle when no name is inputted
    if outputName == None:
        outputName = os.path.basename(pathToFolder).split('/')[-1]

    finalPath = os.path.join(outputPath, outputName) + '.mse-set'

    zf = zipfile.ZipFile(finalPath, mode="w")
    try:
        for filename in os.listdir(pathToFolder):
            # Some error handling on my part
            try: 
                filename.index(".")
                # print(f"File {filename} strange ending! This may break things; go tell Piguy about it")
            except:
                pass
            zf.write(os.path.join(pathToFolder, filename), filename, compress_type=zipfile.ZIP_DEFLATED)
    except FileNotFoundError:
        print("that's really odd; file not found despite checking for all the files here")
    finally:
        zf.close()

    # Delete the originating unzipped set
    if deleteOrigFolder:
        deleteSetFolder(pathToFolder)
    
    return finalPath

### Grabs the set symbol based on the line defined in `set` 
# pathToFolder: path to the unzipped folder
# 
# returns -- path to the `.mse-symbol`, or None if not
def getSetSymbolPath(pathToFolder):
    pathToSet = setFile(pathToFolder)
    for ln in getTopFileData(pathToSet):
        if ("symbol: " in ln) and not ("symbol: \n" in ln): # error handle for blank symbol line
            return os.path.join(pathToFolder, ln.replace("\tsymbol: ", "")[:-1]) # -1 cuts out new line character

    print("No set symbol found!")
    return None

### Gets an array of all the paths to all the image files\
### Done by process of elimination -- any file that isn't `set` or `.mse-symbol` is an image
# pathToFolder: path to the unzipped folder
# 
# returns -- array with the paths to all the image files
def getImagePaths(pathToFolder):
    imagePaths = []
    for file in os.listdir(pathToFolder):
        if file != "set" and file.split(".")[-1] != "mse-symbol":
            imagePaths.append(os.path.join(pathToFolder, file))
    return imagePaths


### Gets the "set" file for an unzipped file
# pathToFolder: path to the unzipped folder
#
# returns -- path to that folder's `set` file
def setFile(pathToFolder):
    
    return pathToFolder + "/set"

### deletes a set folder
### notably does not recurse since set folders are never nested
### VERY DANGEROUS BE CAREFUL YOU SPECIFY YOUR PATHS RIGHT
# path: path to the input folder
#
# returns -- Nothing
def deleteSetFolder(path):
    # safety check
    if not ("set" in os.listdir(path)):
        raise FileNotFoundError("I DON'T SEE A `set` FILE IN THIS FOLDER!!! \nPLEASE DOUBLE CHECK YOUR CODE; THIS IS A DANGEROUS FUNCTION.")

    contents = os.listdir(path)
    for obj in contents:
        os.remove(os.path.join(path, obj))
    os.rmdir(path) 

### gets the stnadalone name of a file from its path
# path: path to the file
#
# returns -- name of the file
def getFilename(path):
    return os.path.basename(path).split('/')[-1]
