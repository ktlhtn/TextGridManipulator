#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Feb 21 16:06:19 2024

@author: lahtine9
"""

'''
Textgrid manipulator functions can be implemented in this file. The main 
requirements for the functions are that they use the tgt module and the function
parameters should be given as a list. The first argument in the list should
always be the tgt grid object that is to be manipulated
'''


import sys
import tgt

def split_by_silence(args=[None, "words", "utterances_300ms_silence_th", 300]):
    
    '''
    Function to create a new intervaltier to an tgt intervaltier based on an 
    existing intervaltier, based on silence between intervals 
    
    Parameters are given as a list of four elements:
        0: the tgt grid object
        1: the name of the existing intervaltier
        2: name of the intervaltier that is to be created
        3: the minimun silence threshold for splitting to consecutive interval
        objects
    '''
    
    if len(args) != 4:
        print("ERROR: This function only takes in four arguments: ")
        print("The tgt intervaltier object, the source intervaltier name, the new intervaltier name and the silence threshold in ms")
        sys.exit()
    
    #separate the arguments into separate objects
    tg_grid, \
    source_interval_tier_name, \
    target_interval_tier_name, \
    silence_th_ms = args
    
    silence_th_ms = float(silence_th_ms)
    
    #init the source intervaltier
    source_interval_tier = tg_grid.get_tier_by_name(source_interval_tier_name)
    
    if target_interval_tier_name in tg_grid.get_tier_names():
        
        tg_grid.delete_tier(target_interval_tier_name)
    
    #init the new interval tier that is to be added
    #start time and end time for the whole tier are the same as for the source
    new_interval_tier = tgt.core.IntervalTier(
        start_time=source_interval_tier.start_time, 
        end_time=source_interval_tier.end_time, 
        name=target_interval_tier_name)
        
    #utterance string, the elements in the source interval tier are concatenated
    #to this variable for as long as the silence threshold is not met
    utterance = ""
    
    #silence threshold in seconds, textgrid uses seconds
    silence_th_s = silence_th_ms/1000
    
    #loop through the source intervals
    for i, source_interval in enumerate(source_interval_tier.intervals):
        
        start_time = source_interval.start_time
        end_time = source_interval.end_time
        
        #if its the first interval
        if i == 0:
            prev_start_time = start_time
            prev_end_time = end_time
            utt_start_time = start_time
            
            utterance = source_interval.text
        
        else:
            
            #if the time between the previous and this interal is less than
            #the given silence threshold parameter
            if start_time - prev_end_time < silence_th_s:
                
                utterance = utterance+" "+source_interval.text
                prev_start_time = start_time
                prev_end_time = end_time
                
            #if the time between the previous and this interval is equal or
            #more than the given silence threshold parameter
            elif start_time - prev_end_time >= silence_th_s:
                
                utt_end_time = prev_end_time
                utt_text = utterance
                
                #new interval ready, add it to the the new interval tier
                new_interval = tgt.core.Interval(utt_start_time, utt_end_time, text = utt_text)
                new_interval_tier.add_interval(new_interval)
                
                #init the next interval content
                utterance = source_interval.text
                utt_start_time = start_time
                prev_start_time = start_time
                prev_end_time = end_time
                
        #it its the last interval    
        if i == (len(source_interval_tier.intervals)-1):
            
            utt_end_time = end_time
            utt_text = utterance
            new_interval = tgt.core.Interval(utt_start_time, utt_end_time, text = utt_text)
            new_interval_tier.add_interval(new_interval)
            
        
    #finally add the complete new intervaltier to the tg grid and return
    tg_grid.add_tier(new_interval_tier)
    
    return tg_grid
    

def intervaltier_finnsentiment(args=[None, "words", "words_sentiment"]):
    
    '''
    Function to create a new intervaltier to an tgt intervaltier based on an 
    existing intervaltier, based on interval spescific sentiment analysis 
    
    Parameters are given as a list of four elements:
        0: the tgt grid object
        1: the name of the existing intervaltier
        2: name of the intervaltier that is to be created
    '''
    from transformers import AutoTokenizer, AutoModelForSequenceClassification
    import numpy as np
    
    model_name = "fergusq/finbert-finnsentiment"

    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSequenceClassification.from_pretrained(model_name)

    sentiment_classes = ["negative", "neutral", "positive"]
    
    if len(args) != 3:
        print("ERROR: This function only takes in four arguments: ")
        print("The tgt intervaltier object, the source intervaltier name and the new intervaltier name")
        sys.exit()
    
    #separate the arguments into separate objects
    tg_grid, \
    source_interval_tier_name, \
    target_interval_tier_name = args
    
    #init the source intervaltier
    source_interval_tier = tg_grid.get_tier_by_name(source_interval_tier_name)
    
    if target_interval_tier_name in tg_grid.get_tier_names():
        
        tg_grid.delete_tier(target_interval_tier_name)
    
    #init the new interval tier that is to be added
    #start time and end time for the whole tier are the same as for the source
    new_interval_tier = tgt.core.IntervalTier(
        start_time=source_interval_tier.start_time, 
        end_time=source_interval_tier.end_time, 
        name=target_interval_tier_name)
        
    #loop through the source intervals
    for i, source_interval in enumerate(source_interval_tier.intervals):
        
        sent_start_time = source_interval.start_time
        sent_end_time = source_interval.end_time
        
        #get the interval text
        words = source_interval.text
        #tokenize words
        tokens = tokenizer(words, return_tensors="pt")
        #get sentiment logits
        logits = model(**tokens).logits
        #get the word matching to the logits argmax index
        sentiment = sentiment_classes[np.argmax(logits.tolist())]
        
        #new interval ready, add it to the the new interval tier
        new_interval = tgt.core.Interval(sent_start_time, sent_end_time, text = sentiment)
        new_interval_tier.add_interval(new_interval)
            
        
    #finally add the complete new intervaltier to the tg grid and return
    tg_grid.add_tier(new_interval_tier)
    
    return tg_grid
        
    