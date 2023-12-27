#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Nov 1 14:15:50 2022

from xml

@author: gu jiefan
"""

import os
import logging
from services.Utils.os import randid

logger = logging.getLogger('DataStructure.Bembody')



class BemBody():
    def __init__(self, name = 'BemProject1',ID = None):
        if ID == None:
            self.__ID = randid()# 为了延后时间，不然太快会出现ID重复的情况 @gu
        else:
            self.__ID = ID
        self.__name = name
        self.__children = {}


    @property
    def ID(self):
        return self.__ID
    

    @property
    def name(self):
        return self.__name
    
    
    @property   
    def children(self):
        return self.__children 

        
    def add(self,c):
        if isinstance(c, dict):
            for k,v in c.items():
                if isinstance(v, SubBody):
                    if k in self.children.keys():
                        logger.warning(f'BemBody.add Failed: ID {k} has already been in BemBody.')
                    else:
                        self.__children[k] = v
                        logger.info(f'BemBody.add: ID {k} has been added in BemBody.')
                else:
                    logger.warning('BemBody.add Failed: SubBody is required in dict.value.')
        elif isinstance(c, list):
            for each in c:
                if isinstance(each, SubBody):
                    if each.ID in self.children.keys():
                        logger.warning(f'BemBody.add Failed: ID {each.ID} has already been in BemBody.')
                    else:
                        self.__children[each.ID] = each
                        logger.info(f'BemBody.add: ID {each.ID} has been added in BemBody.')
                else:
                    logger.warning('BemBody.add Failed: SubBody is required in list.')
        elif isinstance(c, SubBody):
            if c.ID in self.children.keys():
                    logger.warning(f'BemBody.add Failed: ID {c.ID} has already been in BemBody.')
            else:
                self.__children[c.ID] = c
                logger.info(f'BemBody.add: ID {c.ID} has been added in BemBody.')
        else:
            logger.warning('BemBody.add Failed: SubBody is required.')
    
    
    def remove(self,c):
        if isinstance(c, dict):
            dellst = []
            for k,v in c.items():
                if isinstance(v, SubBody):
                    if k in self.children.keys():
                        dellst.append(k)
                    else:
                        logger.warning(f'BemBody.remove Failed: ID {k} has not been in BemBody.')
                else:
                    logger.warning('BemBody.remove Failed: SubBody is required in dict.value.')
            if dellst != []:
                self.remove_by_id(dellst)
        elif isinstance(c, list):
            dellst = []
            for each in c:
                if isinstance(each, SubBody):
                    if each.ID in self.children.keys():
                        dellst.append(k)
                    else:
                        logger.warning(f'BemBody.remove Failed: ID {each.ID} has not been in BemBody.')
                else:
                    logger.warning('BemBody.remove Failed: SubBody is required in list.')
            if dellst != []:
                self.remove_by_id(dellst)
        elif isinstance(c, SubBody):
            self.remove_by_id(c.ID)
        else:
            logger.warning('BemBody.remove Failed: SubBody is required.')
            
    
    def remove_by_id(self,cid):
        if isinstance(cid, list):
            for k in cid:
                if self.children.pop(k,False):
                    logger.info(f'BemBody.remove_by_id: ID {k} has been removed from BemBody.')
                else:
                    logger.warning(f'BemBody.remove_by_id Failed: ID {k} has not been in BemBody.')
        elif isinstance(cid, str):
            if self.children.pop(cid,False):
                logger.info(f'BemBody.remove_by_id: ID {cid} has been removed from BemBody.')
            else:
                logger.warning(f'BemBody.remove_by_id Failed: ID {cid} has not been in BemBody.')
        else:
            logger.warning('BemBody.remove_by_id Failed: str or [str] is required.')        


    def remove_by_name(self,name):
        if isinstance(name, list):
            dellst = []
            for each in name:
                if isinstance(each, str):
                    if self.child(each).ID in self.children.keys():
                        dellst.append(each.ID)
                    else:
                        logger.warning(f'BemBody.remove_by_name Failed: ID {each.ID} has not been in BemBody.')
                else:
                    logger.warning('BemBody.remove_by_name Failed: str is required in list.')
            if dellst != []:
                self.remove_by_id(dellst)
        elif isinstance(name, str):
            self.remove_by_id(self.child(name).ID)
        else:
            logger.warning('BemBody.remove_by_name Failed: str is required.')
            
        
    def child(self,name):
        for k,each in self.children.items():
            if each.name == name:
                return each
        return None  

         
    def search_id(self,cid):
        s = None
        for k,each in self.children.items():
            if k == cid:
                s = each
                break
            else:
                s = each.search_id(cid)
                if s != None:
                    break
        if s == None:
            print(f'BemBody.search_id Failed: cannot find {cid} in {self.__name}.')
            return None
        else:
            return s
        
    
    def childrenID(self):
        return self.__children.keys()
    
  
    def get_all_id(self):
        l = {}
        for k,v in self.children.items():
            l[k] = v.get_all_id()
        return {self.ID:l}
        
    
    def traverse(self):
        print(self.ID)
        print("-"*8 + self.__name + "-"*8)
        print(list(self.__children.keys()))
        for k,v in self.__children.items():
            v.traverse()            
            

class SubBody():
    def __init__(self,name,ID = None):
        if ID == None:
            self.__ID = randid()# 为了延后时间，不然太快会出现ID重复的情况 @gu
        else:
            self.__ID = ID
        self.__name = name
        self.__children = {}

    @property
    def name(self):
        return self.__name
    
    @property   
    def children(self):
        return self.__children
    
    @property 
    def ID(self):
        return self.__ID


    def child(self,name):
        for k,each in self.children.items():
            if each.name == name:
                return each
        return None 


    def add(self,c):
        if isinstance(c, dict):
            for k,v in c.items():           
                if k in self.children.keys():
                    logger.warning(f'BemBody.add Failed: ID {k} has already been in BemBody.')
                else:
                    self.__children[k] = v
                    logger.info(f'BemBody.add: ID {k} has been added in BemBody.')

        elif isinstance(c, list):
            for each in c:
                if each.ID in self.children.keys():
                    logger.warning(f'BemBody.add Failed: ID {each.ID} has already been in BemBody.')
                else:
                    self.__children[each.ID] = each
                    logger.info(f'BemBody.add: ID {each.ID} has been added in BemBody.')

        else:
            if c.ID in self.children.keys():
                    logger.warning(f'BemBody.add Failed: ID {c.ID} has already been in BemBody.')
            else:
                self.__children[c.ID] = c
                logger.info(f'BemBody.add: ID {c.ID} has been added in BemBody.')
       
        
    def remove(self,c):
        if isinstance(c, dict):
            dellst = []
            for k,v in c.items():
                if k in self.children.keys():
                    dellst.append(k)
                else:
                    logger.warning(f'BemBody.remove Failed: ID {k} has not been in BemBody.')
            if dellst != []:
                self.remove_by_id(dellst)
        elif isinstance(c, list):
            dellst = []
            for each in c:

                    if each.ID in self.children.keys():
                        dellst.append(k)
                    else:
                        logger.warning(f'BemBody.remove Failed: ID {each.ID} has not been in BemBody.')
            if dellst != []:
                self.remove_by_id(dellst)
        else:
            self.remove_by_id(c.ID)
            
    
    def remove_by_id(self,cid):
        if isinstance(cid, list):
            for k in cid:
                if self.children.pop(k,False):
                    logger.info(f'BemBody.remove_by_id: ID {k} has been removed from BemBody.')
                else:
                    logger.warning(f'BemBody.remove_by_id Failed: ID {k} has not been in BemBody.')
        elif isinstance(cid, str):
            if self.children.pop(cid,False):
                logger.info(f'BemBody.remove_by_id: ID {cid} has been removed from BemBody.')
            else:
                logger.warning(f'BemBody.remove_by_id Failed: ID {cid} has not been in BemBody.')
        else:
            logger.warning('BemBody.remove_by_id Failed: str or [str] is required.')        


    def remove_by_name(self,name):
        if isinstance(name, list):
            dellst = []
            for each in name:
                if isinstance(each, str):
                    if self.child(each).ID in self.children.keys():
                        dellst.append(each.ID)
                    else:
                        logger.warning(f'BemBody.remove_by_name Failed: ID {each.ID} has not been in BemBody.')
                else:
                    logger.warning('BemBody.remove_by_name Failed: str is required in list.')
            if dellst != []:
                self.remove_by_id(dellst)
        elif isinstance(name, str):
            self.remove_by_id(self.child(name).ID)
        else:
            logger.warning('BemBody.remove_by_name Failed: str is required.')


    def search_id(self,cid):
        s = None
        for k,each in self.children.items():
            if k == cid:
                s = 1
                break
        if s == None:
            print(f'BemBody.search_id Failed: cannot find {cid} in {self.__name}.')
            return None
        else:
            return each          
    
    
    def childrenID(self):
        return self.__children.keys()
    
    
    def get_all_id(self):
        return {self.ID:self.__children.keys()}
        
    
    def traverse(self):
        print("-"*8 + self.__name + "-"*8)
        print(list(self.__children.keys()))

#%% 几何分项
class Buildings(SubBody):
    def __init__(self):
        super().__init__('Buildings',ID = None)
 
        
class Surfaces(SubBody):
    def __init__(self):
        super().__init__('Surfaces')
    
    
class WindowDoors(SubBody):
    def __init__(self):
        super().__init__('WindowDoors')


class Spaces(SubBody):
    def __init__(self):
        super().__init__('Spaces')
        
        
class SpaceLists(SubBody):
    def __init__(self):
        super().__init__('SpaceLists')
    
    
class Zones(SubBody):
    def __init__(self):
        super().__init__('Zones')
    
    
class ZoneLists(SubBody):
    def __init__(self):
        super().__init__('ZoneLists')


class Obstacles(SubBody):
    def __init__(self):
        super().__init__('Obstacles')
        

class StairEscalators(SubBody):
    def __init__(self):
        super().__init__('StairEscalators')


class Facilities(SubBody):
    def __init__(self):
        super().__init__('Facilities')
    
        
class Wings(SubBody):
    def __init__(self):
        super().__init__('Wings')
        
        
#%% 系统分项
class Systems(SubBody):
    def __init__(self):
        super().__init__('Systems')

        
class Loops(SubBody):
    def __init__(self):
        super().__init__('Loops')

        
class Devices(SubBody):
    def __init__(self):
        super().__init__('Devices')

        
class Components(SubBody):
    def __init__(self):
        super().__init__('Components')
 
        
class Ports(SubBody):
    def __init__(self):
        super().__init__('Ports')
 
    
class Auxiliaries(SubBody):
    def __init__(self):
        super().__init__('Auxiliaries')
        
#%% 时间表分项       
class Lights(SubBody):
    def __init__(self):
        super().__init__('Lights')


class Peoples(SubBody):
    def __init__(self):
        super().__init__('Peoples')


class Equips(SubBody):
    def __init__(self):
        super().__init__('Equips')   
    
    
class Infils(SubBody):
    def __init__(self):
        super().__init__('Infils')   
    

#%% 材料结构分项      
class Materials(SubBody):
    def __init__(self):
        super().__init__('Materials') 
    
    
class Constructions(SubBody):
    def __init__(self):
        super().__init__('Constructions')
    
    
    