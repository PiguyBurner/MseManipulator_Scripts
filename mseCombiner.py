import os
import shutil
import getopt, sys

import mseManipulator as m

# used for dissecting image names more cleanly. Intentionally unlikely to ever be put on a card.
TEMPORARY_IMAGE_NAME = "TEMPORARY_IMAGE_TITLE_TO_BE_OVERWRITTEN_LATER"

### Combines all MSE files into a single master file
# templatePath: path to a template mse-set file for settings
# inputFolderPath: folder containing all set files to be condensed
# outputName: name for the combined file. Defaults to "combined.mse-set"
# outputPath: path to where you should output the final combined `mse-set` file. Defaults to current directory
# deleteFolders: delete the unzipped folders. Defaults to true
# 
# returns -- None
def combineMseFiles(templatePath, inputFolderPath, outputPath="./", outputName="combined", deleteFolders=True):
    print("Combining sets!")

    # set up combined set folder
    finalFolderPath = os.path.join(outputPath, outputName)
    os.mkdir(finalFolderPath)
    m.makeSetFile(finalFolderPath)
    
    # pull apart the template file
    templateFolderPath = m.decompress(templatePath, "template")
    tempateSetTxt = m.setFile(templateFolderPath)
    topBlock, bottomBlock = m.getSetFileData(tempateSetTxt)

    # copy over the set symbol path
    setSymbolPath = m.getSetSymbolPath(templateFolderPath)
    if setSymbolPath != None:
        shutil.copy(setSymbolPath, os.path.join(finalFolderPath, m.getFilename(setSymbolPath)))

    # clean up template folder -- it is no longer needed
    if deleteFolders:
        m.deleteSetFolder(templateFolderPath)



    # append the top block of settings to the set file
    m.appendToSetFile(finalFolderPath, topBlock)

    # Renumber images to cooperate all in the new file
    imageCounter = 1 # indexing at 1 bewcuase that is what MSE does :(

    for st in os.listdir(inputFolderPath):
        setFolder = m.decompress(os.path.join(inputFolderPath, st))
        cards = m.getCards(m.setFile(setFolder))
        imagePaths = m.getImagePaths(setFolder)

        for img in imagePaths:
            oldImgName = m.getFilename(img)
            # copy the image over to the new set file
            shutil.copy(img, os.path.join(finalFolderPath, f"image{imageCounter}"))

            # replace old image name with *temporary* one until all done with this set
            # this reduces the likelihood of changing one image's name from "image1" to "image2" while "image2" is already a file that exists
            for i in range(len(cards)):
                cards[i] = cards[i].replace(f": {oldImgName}\n",f": {TEMPORARY_IMAGE_NAME}{imageCounter}\n")
            imageCounter += 1

        # now replace any instance of the Temporary Image Name to classic "image" as used in mse
        for i in range(len(cards)):
            cards[i] = cards[i].replace(TEMPORARY_IMAGE_NAME, "image")
        
        # copy the cards into the `set` file
        m.appendToSetFile(finalFolderPath, cards)

        # clean up current folder
        if deleteFolders:
            m.deleteSetFolder(setFolder)

    # append the bottom block of the settings to set file
    m.appendToSetFile(finalFolderPath, bottomBlock)

    # zip up new set
    ret = m.zipMseSet(finalFolderPath, outputPath, outputName, deleteOrigFolder=deleteFolders)

    print("File combining complete!")
    return ret


def main():
    # variables for running
    templatePath = None
    pth = None

    # Arguments to run satan-ified version
    args = sys.argv[1:]
    options = "ht:p:"
    long_options = ["help", "template=", "path="]

    try:
        arguments, values = getopt.getopt(args, options, long_options)
        for i in range(len(arguments)):
            currentArg = arguments[i][0]
            currentValue = arguments[i][1]

            # help options
            if currentArg.lower() in ["-h", "--help"]:
                print("-h --help: help options, aka what you are reading now.")
                print("-t --template: path to the template file. Reminder this will not be combined; it is just the template for set info.")
                print("-p --path: Path of the folder containing all the sets to combine")
                print("\n")
                return
            elif currentArg.lower() in ["-t", "--template"]:
                templatePath = currentValue
            elif currentArg.lower() in ["-p", "--path"]:
                pth = currentValue

    except getopt.error as err:
        print(str(err))
        return


    print("Starting MSE Combiner. All will be One.")

    if templatePath == None:
        print("please specify a path to the template file with `-t <path>`")
        return 
    if pth == None:
        print("please specify a path with `-p <path>`")
        return

    # if we were given a directory
    combineMseFiles(templatePath, pth)

    print("Combiner complete! All is now one.")


if __name__ == "__main__":
    main()