#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Nov  2 18:56:20 2022

This file consists of some functions to deal with os.

And generate unique random ID for bembody.

@author: gu
"""
from uuid import uuid1

def file_name(path):
    '''
    #规范化的输入路径（mac、win、linux） @Sen
    Parameters
    ----------
    path : string
        输入路径.

    Returns
    -------
    Name : string
        规范化的输入路径.

    '''
    try:
        PathReverse = path[::-1]
        Suffix = PathReverse[: PathReverse.find('.') + 1][::-1]
        if '/' in path and '\\' in path:
            Name = PathReverse[len(Suffix):min(PathReverse.find('\\'), PathReverse.find('/'))][::-1]
        elif '/' in path:
            Name = PathReverse[len(Suffix):PathReverse.find('/')][::-1]
        elif '\\' in path:
            Name = PathReverse[len(Suffix):PathReverse.find('\\')][::-1]
        else:
            Name = path[:len(path) - len(Suffix)]
        if Name.endswith("_checked"):
            Name = Name[:-8]
        else:
            pass
        return Name
    except:
        print('FileName:输入的文件路径出错')


def randid():
    return str(uuid1().time)
    
    
    
    
    
    
    
    
    
    
    