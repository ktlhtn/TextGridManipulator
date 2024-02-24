#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Feb 21 14:27:27 2024

@author: lahtine9
"""

import tgt
import sys
import textgrid_manipulators
import os 

if __name__ == "__main__":
    
    '''
    This is the main script used for augmenting existing TextGrid files
    The script assumes that the data is located in a datastructure as follows:
        /data_root/dataset_part_dir/textgrid_dir_name/*.TextGrid
    The user needs to define the data_root and the textgrid_dir_name directories
    either in script or as command line parameters
    
    The script also uses a user implemnted function for the TextGrid manipulation
    the function should be implemented in the file "textgrid_manipulators.py"
    
    Minimum required parameters:
        data_root: dataset root directory, under this dir there should be directories
        that contain the whole dataset parts
        
        textgrid_dir_name: a directory where the TextGrid files are located for
        each dataset part
        
        manipulator_name: the name of the function used for TextGrid manipulation
        
    The rest of the parameters are arguments fo the manipulator function,
    they should be given after the minimum required parameters. The order of the
    parameters requires knowledge of the manipulator function requirements. 
    
    The example manipulates the TextGrid file by reading an existing intervaltier
    called "words" and adds an intervaltier called "utterances_300ms_silence_th",
    which compiles utterances from the words intervaltier using a 300ms silence
    threshold as the between utterance silence criteria.
    
    NOTE! Calling this script replaces the .TextGrid files in the textgrid directory
    with the manipulated ones, so don't test new manipulators with the actual dataset
    '''
    
    #if no command line arguments are given, an example using an existing
    #manipulator function
    if len(sys.argv) < 4:
        
        data_root = "/Volumes/T7/LahjoitaPuhetta/finnish_data/puhelahjat/"
        textgrid_dir_name = "/alignments_manual/"
        manipulator_name = "split_by_silence"
        
        interval_tier_name = "utterances_300ms_silence_th"
        source_interval_tier_name = "words"
        interval_silence_th = 300
        
        manipulator_arguments = [source_interval_tier_name, interval_tier_name, interval_silence_th]
        
    else: 
        
        manipulator_arguments = []
        
        #parse the commandline arguments, the first three are hard coded 
        #(data_root, textgrid_dir_name and manipulator_name), the rest are
        #appended to the manipulator_arguments list
        for i, arg in enumerate(sys.argv):
            
            if i == 0:
                continue
            
            if i == 1:
                
                data_root = arg
                
            elif i == 2:
                
                textgrid_dir_name = arg
            
            elif i == 3:
                
                manipulator_name = arg
                
            else:
                
                manipulator_arguments.append(arg)
            
    
    #check that the manipulator function exists
    if hasattr(textgrid_manipulators, manipulator_name):
        
        #init manipulator function object
        manipulator = getattr(textgrid_manipulators, manipulator_name)
        
        #loop through the textgrid directories in the dataset
        for data_dir in os.listdir(data_root):
            
            if not os.path.isdir(data_root+data_dir):
                continue
            
            tg_dir = data_root+data_dir+"/"+textgrid_dir_name
            
            #loop through the textgrid files
            for tg_file in os.listdir(tg_dir):
                
                if not tg_file.endswith(".TextGrid"):
                    continue
                
                fullpath_tg_file = tg_dir+"/"+tg_file
                
                #fullpath_tg_file = "/Users/lahtine9/workwork/python_ml_utils/textgrid/testi.TextGrid"
                
                grid = tgt.io.read_textgrid(filename=fullpath_tg_file)
                
                #insert the tgt grid object as the first one to the 
                #manipulator arguments list
                manipulator_arguments.insert(0, grid)
                
                print("Manipulating ")
                print(tg_file)
                print("with "+manipulator_name)
                print("Arguments: ")
                print(manipulator_arguments)
                
                #manipulate the textgrid
                manipulated_grid = manipulator(manipulator_arguments)
                
                #store the manipulated textgrid, replaces the original file
                #with the manipulated one!
                tgt.io.write_to_file(manipulated_grid, 
                                     fullpath_tg_file,
                                     format='long')
                
                #make room for the next tgt grid, this file is done now 
                manipulator_arguments.pop(0)
    
    else:
        
        print("ERROR: Manipulator function not found")