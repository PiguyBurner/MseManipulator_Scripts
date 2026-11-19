import os
import re
import getopt, sys

import mseManipulator as m

SANTA_ART_PHRASES = [
    ": Art by Santa\n",
    ": Santa\n",
    ": Me\n"
]

SATAN_ART_PHRASES = [
    ": Art by Satan\n",
    ": Satan\n",
    ": Me\n" 
]

### Creates "santa-ified" .mse-set file by replacing all instances of designerName with Santa and removing from autocount
# inputFilePath: .mse-file
# designerName: the person who made this file
# recipientName: the person who will recieve this as a gift
# outputPath: path to where to put the outputted file
# outputName: name of the final output folder. Defaults to "None" for naming it the same as the input but with "_SANTA" (or "_SATAN")
# deleteFolders: delete the unzipped folders. Defaults to true
# isSatan: flag for whether or not this is being used as a Satan prepper
# 
# returns -- path to the new file
def santaify(inputFilePath, designerName, recipientName, outputPath="./", outputName=None, deleteFolders=True, isSatan=False):
    curCardName = "" # used for logging

    # handle file name name up front
    if outputName == None:
        outputName = m.getFilename(inputFilePath) + endTag(isSatan)

    # open up the file
    dc = m.decompress(inputFilePath, outputName)

    # pull out set file data
    setTextArr = m.getFromSetFile(m.setFile(dc))

    # big old iterate to "fix" the set file
    # # Things are done the way they are in here intentionally -- I can't be bothered to rewrite it. Blame past Piguy
    for i in range(len(setTextArr)):

        # track the current card name -- can be helpful for file review via logging
        if "\tname: " in setTextArr[i]:
            curCardName = setTextArr[i].split("\tname: ")[-1][:-1]
        
        ### Card Autocount ###
        # automatic card numbers should be **OFF**
        setTextArr[i] = setTextArr[i].replace("automatic_card_numbers: yes","automatic_card_numbers: no")

        # Cards with styling already on
        setTextArr[i] = setTextArr[i].replace("has_styling: true\n\tstyling_data:","has_styling: true\n\tstyling_data:\n\t\tremove_from_autocount: yes")

        # Cards with styling off
        setTextArr[i] = setTextArr[i].replace("has_styling: false","has_styling: true\n\tstyling_data:\n\t\tremove_from_autocount: yes\n\t\tother_options: remove from autocount")

        # DFCs and other frames handle things in other_options
        if ("other_options: " in setTextArr[i]) and not ("remove from autocount" in setTextArr[i]):
            setTextArr[i] = setTextArr[i].replace("other_options: ", "other_options: remove from autocount, ")
 
        ### Custom Card Number -- "For <RECIPIENT>" ###
        setTextArr[i] = setTextArr[i].replace("\tcard_code_text:", "\tcustom_card_number: For " + recipientName + "\n\tcard_code_text:")

        ### Designer credit and credit brush ###
        # Note: might have problems if there is already something on this line!
        setTextArr[i] = setTextArr[i].replace("\tcustom_card_number:", "\tadditional_credit: " + designerName +"\n\tadditional_credit_brush: mechanics\n\tcustom_card_number:")


        ### illustrator overwrite check ###
        for artCheck in SANTA_ART_PHRASES:
            if artCheck in setTextArr[i]:
                print(f"***Artist credit overwritten to \"{designerName}\" for {curCardName}")
                setTextArr[i] = setTextArr[i].replace(f": {artCheck}\n", ": " + designerName + "\n")

        ################## Satan Modifications ######################
        if isSatan:
            ### Illustrator overwrite check ###
            for artCheck in SATAN_ART_PHRASES:
                if artCheck in setTextArr[i]:
                    print(f"***Artist credit overwritten to \"{designerName}\" for {curCardName}")
                    setTextArr[i] = setTextArr[i].replace(f": {artCheck}\n", ": " + designerName + "\n")

            ### "SATAN" to vorthos box ###
            setTextArr[i] = setTextArr[i].replace("card_code_text_3: \n", 
                              "card_code_text_3: \n" + 
                              "\tvorthos_box: SATAN\n")


    # overwrite the new set file with a blank one
    m.makeSetFile(dc)
    m.appendToSetFile(dc, setTextArr)

    # zip up the new guy
    m.zipMseSet(dc, outputPath, outputName, deleteFolders)    


# Overload with just the inputted file path
def _santaify(inputFilePath, outputPath="./", isSatan=False):
    recipient, santa = identifyRecipientAndSanta(m.getFilename(inputFilePath))
    
    outputName = m.getFilename(inputFilePath).split(".")[0] + endTag(isSatan)


    if recipient == None or santa == None:
        print(f"Ignoring file at {inputFilePath}")
    else:
        santaify(inputFilePath, santa, recipient, outputPath=outputPath, outputName=outputName, isSatan=isSatan)


# Helper that runs santaify as Satan
def satanify(inputFilePath, designerName, recipientName, outputPath="./", outputName=None, deleteFolders=True):
    santaify(inputFilePath, designerName, recipientName, outputPath, outputName, deleteFolders, isSatan=True)

# Helper that grabs whether to do "_santa" or "_satan"
def endTag(isSatan):
    ret = "_SATAN" if isSatan else "_SANTA"
    return ret


### when given a filename, assuming it is in the correct format, pulls out the
### If not the correct format, throws a small tantrum in the command line so you can yell at someone for naming their file incorrectly
### Accounts for weird google drive nonsense where account names might be appended to the end
# filename: the name of the file being looked at
#
# returns: santa, recipient.
# error: if the file is named incorrectly, rather than stop the run, returns None
def identifyRecipientAndSanta(filename):
    #################################################################################
    ################## for-<Recipient>-from-<Santa>-SSgift<whatever junk you want>.mse-set ##################
    #################################################################################
    if not re.search(r"^for-[^-]+-from-[^-]+-SSgift*.\.mse-set", filename): # the magic of regex
        print(f"{filename} not named in the correct format!")
        print(f"expected format: for-<recipient>-from-<santa>-SSgift.mse-set")
        return None, None

    spt = filename.split("-")
    recipient = spt[1]
    santa = spt[3]
    return recipient, santa

### Main function for running the santa prepper
def main():
    # variables for running
    isSatan = False
    pth = None

    # Arguments to run satan-ified version
    args = sys.argv[1:]
    options = "hnp:"
    long_options = ["help", "satan", "path="]

    try:
        arguments, values = getopt.getopt(args, options, long_options)
        for i in range(len(arguments)):
            currentArg = arguments[i][0]
            currentValue = arguments[i][1]

            # help options
            if currentArg.lower() in ["-h", "--help"]:
                print("-h --help: help options, aka what you are reading now")
                print("-n --satan: run satan version instead")
                print("-p --path: Path to the files to be santa-ed. If a path to a folder, runs on the entire folder. If a single file, runs on thatt file.")
                print("\n")
                return
            elif currentArg.lower() in ["-n", "--satan"]:
                isSatan = True
            elif currentArg.lower() in ["-p", "--path"]:
                pth = currentValue

    except getopt.error as err:
        print(str(err))
        return


    if isSatan:
        print("Mwahaha! Starting Satan prepper. Hope you prepped your Pitchfork Devils.")
    else:
        print("Starting MSE Santa prepper! Time for a Goblin Sleigh Ride.")

    if pth == None:
        print("please specify a path with `-p <path>`")
        return

    # if we were given a directory
    if os.path.isdir(pth):
        print(f"Processing contents of folder at {pth}!")
        # run on each file in there

        # quick name clean in case folder path inputted ends with a slash
        if pth[-1] in ["/", "\\"]:
            pth = pth[:-1]

        newPth = os.path.join( "./", os.path.basename(pth) + endTag(isSatan))
        os.mkdir(newPth)
        for filename in os.listdir(pth):
            _santaify(os.path.join(pth, filename), os.path.join(newPth, filename), isSatan=isSatan)

    # if we were given a single file
    else:
        print(f"Processing single file {pth}")
        _santaify(pth, isSatan=isSatan)

    print("Prepper completed!")

if __name__ == "__main__":
    main()