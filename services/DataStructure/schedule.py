#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Jan 12 08:15:58 2023

@author: gu jiefan
"""
#%% Schedule   
class Schedule():
    def __init__(self, name):
        self.__name = name
    
    @property
    def name(self):
        return self.__name


#%% Information
class ZonePara():
    def __init__(self, ID:str, name:str, schedule, value, unit):
        self.__ID = ID
        self.__name = name
        self.schedule = schedule
        self.value = value
        self.unit = unit       


    @property
    def ID(self):
        return self.__ID
        
    
    @property
    def name(self):
        return self.__name

    
class Light(ZonePara):
    def __init__(self,ID:str, name:str, schedule, value, unit = 'Watts/Area'):
        super().__init__(ID, name, schedule, value, unit)      
    
    
class Equip(ZonePara):
    def __init__(self,ID:str, name:str, schedule, value, unit = 'Watts/Area'):
        super().__init__(ID, name, schedule, value, unit)       


class People(ZonePara):
    def __init__(self,ID:str,  name:str, schedule, value, unit = 'Area/Person'):
        super().__init__(ID, name, schedule, value, unit)       


class Infil(ZonePara):
    def __init__(self,ID:str,  name:str, schedule, value, unit = 'AirChanges/Hour'):
        super().__init__(ID, name, schedule, value, unit) 
        
        
        
        
        
        
        