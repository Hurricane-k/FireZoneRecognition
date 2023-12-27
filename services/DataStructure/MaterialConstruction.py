#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Fri Jan  5 07:53:53 2023

This is the classes of  constructions and materials.

@author: gu
"""

#%% Material

class Material():
    def __init__(self, name:str,roughness,thickness,conductivity,density,
                 specificHeat,thermalAbsorptance = 0.9,
                 solarAbsorptance = 0.7, visibleAbsorptance = 0.7):
        self.name = name
        self.roughness = roughness
        self.thickness = thickness
        self.conductivity = conductivity
        self.density = density
        self.specificHeat = specificHeat
        self.thermalAbsorptance = thermalAbsorptance
        self.solarAbsorptance = solarAbsorptance
        self.visibleAbsorptance = visibleAbsorptance
        
    
class NoMassMaterial(Material):
    def __init__(self,name:str,roughness,thermalResistance,thermalAbsorptance = 0.9,
                 solarAbsorptance = 0.7, visibleAbsorptance = 0.7):
        self.name = name
        self.roughness = roughness
        self.thermalResistance = thermalResistance 
        self.thermalAbsorptance = thermalAbsorptance
        self.solarAbsorptance = solarAbsorptance
        self.visibleAbsorptance = visibleAbsorptance
        
        
class AirGap(Material):
    def __init__(self,name:str,thermalResistance):
        self.name = name
        self.thermalResistance = thermalResistance    
        
        
class InfraredTransparentMaterial(Material):
    def __init__(self,name:str):
        self.name = name        
        
# TODO
class GasMaterial(Material):
    pass   

# TODO 
class ShadeMaterial(Material):
    pass

class WindowMaterial(Material):
    def __init__(self,name:str,UFactor,SHGC):
        self.name = name
        self.UFactor = UFactor  
        self.SHGC = SHGC

     
#%% Construction
class Construction():
    def __init__(self,name:str,layers):
        self.__name = name
        self.__layers = layers 
    
    def add_layer(self,layer):
        if isinstance(layer, str):
            self.__layers.append(layer)
        elif isinstance(layer, list):
            self.__layers = self.__layers + layer
        else:
            raise TypeError("str or list of str expected")

















       
    