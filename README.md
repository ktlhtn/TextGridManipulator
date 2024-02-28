# TextGridManipulator
An extendable python script for manipulating existing TextGrid annotations


# Example 1 

## Create an intervaltier called "utterances_300ms_silence_th" based on an existing intervaltier called "words"


The script goes through all TextGrid files located in data_root/dataset_part/textgrid_dir_name/, uses the "words" intervaltier to create an "utterances_300ms_silence_th" intervaltier to each TextGrid file. The new intervaltier contains utterances compiled of "words" intervals, so that the minimum silence between two consecutive words is 300ms. 


Command: python manipulate_textgrid.py /data_root/ /textgrid_dir_name/ split_by_silence words utterances_300ms_silence_th 300


# Example 2 

## Create an intervaltier called "utterances_300ms_silence_th_sentiment" based on an existing intervaltier called "utterances_300ms_silence_th"

The script goes through all TextGrid files located in data_root/dataset_part/textgrid_dir_name/, uses the "utterances_300ms_silence_th" intervaltier to create an "utterances_300ms_silence_th_sentiment" intervaltier to each TextGrid file. The new intervaltier contains utterance sentiments (positive, negative, neutral) compiled of "utterances_300ms_silence_th" intervals, using the "finnsentiment" -model available in huggingface. This manipulator assumes the finnish language. 


 Command: python manipulate_textgrid.py /data_root/ /textgrid_dir_name/ intervaltier_finnsentiment utterances_300ms_silence_th utterances_300ms_silence_th_sentiment 