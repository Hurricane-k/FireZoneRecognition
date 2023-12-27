#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Nov 1 14:14:50 2022

This is the data structure about building.

@author: gu jiefan
"""

from copy import copy, deepcopy
import logging
import re
from services.DataStructure.baseGeo import Point, Polygon, Cube,LineSegment, MultiLineSegment
from services.DataStructure.schedule import Light,Equip,People,Infil
from services.DataStructure.bemBody import *

logger = logging.getLogger('geo')


# %% Surface
# 基础平面， surface和polygon的区别在于，surface有其他属性和厚度，因此有内外面之分
# 生成surface是用中线生成
class Surface(Polygon):
    def __init__(self, shell=None, holes=None, unit='m'):
        super().__init__(shell, holes, unit)
        self._ID = None
        self._name = None
        self._type = 'Surface'
        self._construction = None
        self._outsideBoundaryCondition = None
        self._adjacentSpace = None
        self._adjacentZone = None
        self._thickness = None
        self._sunExposure = None
        self._windExposure = None
        self._isFireWall = False
        self._zone = None
        self._space = None
        self._building = None

    @property
    def ID(self):
        return self._ID

    @property
    def name(self):
        return self._name

    @property
    def type(self):
        return self._type

    @property
    def construction(self):
        return self._construction

    @property
    def adjacentSpace(self):
        return self._adjacentSpace

    @property
    def adjacentZone(self):
        return self._adjacentZone
    
    @property
    def thickness(self):
        return self._thickness

    @property
    def outsideBoundaryCondition(self):
        return self._outsideBoundaryCondition

    @property
    def sunExposure(self):
        return self._sunExposure

    @property
    def windExposure(self):
        return self._windExposure

    @property
    def isFireWall(self):
        return self._isFireWall

    @property
    def floor(self):
        f = self.ID.split('::')[0]
        return f[0] + str(int(f[1:]) + 1)  # 因为编号是从0开始编的

    @property
    def zone(self):
        return self._zone

    @property
    def space(self):
        return self.ID.rsplit('::', 1)[0]

    @property
    def building(self):
        return self.ID.split('::')[1]

    def __dict__(self):
        sDict = {}
        sDict['shell'] = []
        for p in self._shell:
            sDict['shell'].append(p.__dict__())
        sDict['holes'] = []
        for s in self._holes:
            plst = []
            for p in s:
                plst.append(p.__dict__())
            sDict['holes'].append(plst)
        sDict['unit'] = self._unit
        sDict['ID'] = self._ID
        sDict['name'] = self._name
        sDict['zone'] = self._zone
        # 为了方便后面读入的时候还原成子类
        sDict['type'] = self._type + '_' + str(type(self)).split('.')[-1].split('\'')[0]
        sDict['construction'] = self._construction
        sDict['outsideBoundaryCondition'] = self._outsideBoundaryCondition
        sDict['adjacentSpace'] = self._adjacentSpace
        sDict['adjacentZone'] = self._adjacentZone
        sDict['thickness'] = self._thickness
        sDict['sunExposure'] = self._sunExposure
        sDict['windExposure'] = self._windExposure
        sDict['isFireWall'] = self._isFireWall
        return sDict


    def set_ID(self, ID):
        self._ID = ID


    def set_name(self, name: str):
        self._name = name
        
    
    def set_zone(self, ID: str):
        self._zone = ID


    def set_zone_init(self):
        name = self.ID.split('::')
        self._zone = name[0] +'::'+ name[1] +'::'+ name[2] +'::Z'+ name[3][1:]
        

    def set_type(self, typ: str):
        self._type = typ

    def set_construction(self, construction: str):
        self._construction = construction

    def set_thickness(self, thickness: float):
        self._thickness = thickness

    def set_sunExposure(self, sunExposure: bool):
        self._sunExposure = sunExposure

    def set_windExposure(self, windExposure: bool):
        self._windExposure = windExposure

    def set_outsideBoundaryCondition(self, outsideBoundaryCondition):
        self._outsideBoundaryCondition = outsideBoundaryCondition

    def set_adjacentSpace(self, adjacentSpace):
        self._adjacentSpace = adjacentSpace

    def set_adjacentZone(self, adjacentZone):
        self._adjacentZone = adjacentZone

    def set_isFireWall(self, isFireWall: bool):
        self._isFireWall = isFireWall

        # 获取内边界面

    def get_inner_polygon(self):
        p = Polygon(shell=self.shell, holes=self.holes, unit=self.unit)
        v = self.normVector.normalised()
        return p.move_by(-0.5 * self.thickness * v)

    # 获取外边界面
    def get_outer_polygon(self):
        p = Polygon(shell=self.shell, holes=self.holes, unit=self.unit)
        v = self.normVector.normalised()
        return p.move_by(0.5 * self.thickness * v)


# 基础平面        
class BaseSurface(Surface):
    def __init__(self, shell=None, holes=None, unit='m'):
        super().__init__(shell, holes, unit)
        self._outsideBoundaryCondition = 'Adiabatic'
        self._sunExposure = False
        self._windExposure = False


# 需要依赖于基础平面的平面（门窗）
class SubSurface(Surface):
    @property
    def baseSurface(self):
        return self.ID.rsplit('::', 1)[0]

    @property
    def zone(self):
        return self.ID.rsplit('::', 2)[0]

    @property
    def space(self):
        return self.ID.rsplit('::', 2)[0]


# 装饰性平面（遮阳装置等）
class DecSurface(Surface):
    @property
    def decdSurface(self):
        return self.ID.rsplit('::', 1)[0]

    @property
    def zone(self):
        s = self.ID.split('::')
        return s[0] + '::' + s[1] + '::' + s[2] + '::' + s[3]

    @property
    def space(self):
        s = self.ID.split('::')
        return s[0] + '::' + s[1] + '::' + s[2] + '::' + s[3]

    # 虚拟墙，可以作为zone的划分边界,但不是space的边界


# 对于xml过来的建筑，所有相交面都存在一个reverse面，reverse面也是虚拟墙
class VirSurface(Surface):
    def __init__(self, shell=None, holes=None, unit='m'):
        super().__init__(shell, holes, unit)
        self._sunExposure = False
        self._windExposure = False


class Wall(BaseSurface):
    def __init__(self, shell=None, holes=None, unit='m'):
        super().__init__(shell, holes, unit)
        self._type = 'Wall'


class ExteriorWall(Wall):
    def __init__(self, shell=None, holes=None, unit='m'):
        super().__init__(shell, holes, unit)
        self._ID = None
        self._name = None
        self._construction = None
        self._outsideBoundaryCondition = 'Outdoors'
        self._adjacentSpace = None
        self._thickness = None
        self._sunExposure = True
        self._windExposure = True


class InteriorWall(Wall):
    pass


class Ceiling(BaseSurface):
    def __init__(self, shell=None, holes=None, unit='m'):
        super().__init__(shell, holes, unit)
        self._type = 'Ceiling'


class Floor(BaseSurface):
    def __init__(self, shell=None, holes=None, unit='m'):
        super().__init__(shell, holes, unit)
        self._type = 'Floor'


class ExposedFloor(Floor):
    def __init__(self, shell=None, holes=None, unit='m'):
        super().__init__(shell, holes, unit)
        self._ID = None
        self._name = None
        self._construction = None
        self._outsideBoundaryCondition = 'Outdoors'
        self._adjacentSpace = None
        self._thickness = None
        self._sunExposure = False
        self._windExposure = True


class InteriorFloor(Floor):
    pass


class RaisedFloor(Floor):
    def __init__(self, shell=None, holes=None, unit='m'):
        super().__init__(shell, holes, unit)
        self._type = 'Floor'


class SlabOnGradeFloor(Floor):
    def __init__(self, shell=None, holes=None, unit='m'):
        super().__init__(shell, holes, unit)
        self._outsideBoundaryCondition = 'Ground'


class Roof(BaseSurface):
    def __init__(self, shell=None, holes=None, unit='m'):
        super().__init__(shell, holes, unit)
        self._ID = None
        self._name = None
        self._type = 'Roof'
        self._construction = None
        self._outsideBoundaryCondition = 'Outdoors'
        self._adjacentSpace = None
        self._thickness = None
        self._sunExposure = True
        self._windExposure = True


class Window(SubSurface):
    def __init__(self, shell=None, holes=None, unit='m'):
        super().__init__(shell, holes, unit)
        self._type = 'Window'


class Door(SubSurface):
    def __init__(self, shell=None, holes=None, unit='m'):
        super().__init__(shell, holes, unit)
        self._type = 'Door'


class Shading(DecSurface):
    pass


class Air(VirSurface):
    pass


class SurfaceFactory():
    def create_surface(self, typ: str, shell=None, holes=None, unit='m'):
        self.result = None
        if typ == 'ExteriorWall':
            self.result = ExteriorWall(shell, holes, unit)
        elif typ == 'InteriorWall':
            self.result = InteriorWall(shell, holes, unit)
        elif typ == 'Ceiling':
            self.result = Ceiling(shell, holes, unit)
        elif typ == 'ExposedFloor':
            self.result = ExposedFloor(shell, holes, unit)
        elif typ == 'InteriorFloor':
            self.result = InteriorFloor(shell, holes, unit)
        elif typ == 'RaisedFloor':
            self.result = RaisedFloor(shell, holes, unit)
        elif typ == 'SlabOnGrade' or 'SlabOnGradeFloor':
            self.result = SlabOnGradeFloor(shell, holes, unit)
        elif typ == 'Roof':
            self.result = Roof(shell, holes, unit)
        elif typ == 'Window':
            self.result = Window(shell, holes, unit)
        elif typ == 'Door':
            self.result = Door(shell, holes, unit)
        elif typ == 'Shading':
            self.result = Shading(shell, holes, unit)
        elif typ == 'VirSurface':
            self.result = VirSurface(shell, holes, unit)
        elif typ == 'Air':
            self.result = Air(shell, holes, unit)
        return self.result


# %% Space
class Space():
    def __init__(self, ID: str, name: str, origin=Point(0, 0, 0),
                 area=None, volume=None, unit='m'):
        self.__ID = ID
        self.__name = name
        origin.change_unit_to(unit)
        self.__origin = origin
        self.__unit = unit
        self.area = area
        self.volume = volume
        self.__light = None
        self.__equip = None
        self.__people = None
        self.__infil = None
        self.__conditionType = None

    @property
    def ID(self):
        return self.__ID

    @property
    def name(self):
        return self.__name

    @property
    def func(self):
        try:
            func = re.findall('_(\D+)', self.__name)[0]
        except:
            func = ""
        return func

    @property
    def unit(self):
        return self.__unit

    @property
    def origin(self):
        return self.__origin

    @property
    def light(self):
        return self.__light

    @property
    def equip(self):
        return self.__equip

    @property
    def people(self):
        return self.__people

    @property
    def infil(self):
        return self.__infil

    @property
    def conditionType(self):
        return self.__conditionType

    def __dict__(self):
        sDict = {}
        sDict['ID'] = self.__ID
        sDict['name'] = self.__name
        sDict['origin'] = self.__origin.__dict__()
        sDict['unit'] = self.__unit
        sDict['area'] = self.area
        sDict['volume'] = self.volume
        try:
            sDict['light'] = self.__light.name
        except:
            sDict['light'] = None
        try:
            sDict['equip'] = self.__equip.name
        except:
            sDict['equip'] = None
        try:
            sDict['people'] = self.__people.name
        except:
            sDict['people'] = None
        try:
            sDict['infil'] = self.__infil.name
        except:
            sDict['infil'] = None
        try:
            sDict['conditionType'] = self.__conditionType
        except:
            sDict['conditionType'] = None
        return sDict

    def set_name(self, name):
        logger.info(f"Space: {self.ID}: name change from \'{self.name}\' to \'{name}\'.")
        self.__name = name

    def cal_floor_area():
        pass

    def set_light(self, light: Light):
        self.__light = light

    def set_equip(self, equip: Equip):
        self.__equip = equip

    def set_people(self, people: People):
        self.__people = people

    def set_infil(self, infil: Infil):
        self.__infil = infil

    def set_conditionType(self, cond):
        self.__conditionType = cond

    def copy(self):
        return copy(self)

    def deepcopy(self):
        return deepcopy(self)


class SpaceList():
    def __init__(self,ID:str, name: str, spaces: list):
        self.__ID = ID
        self.__name = name
        self.__spaces = spaces

    @property
    def ID(self):
        return self.__ID
    
    @property
    def name(self):
        return self.__name

    @property
    def spaces(self):
        return self.__spaces
    
    
    def __dict__(self):
        sDict = {}
        sDict['ID'] = self.__ID
        sDict['name'] = self.__name
        sDict['spaces'] = self.__spaces
        return sDict



    def add_space(self, space):
        if isinstance(space, str):
            self.__spaces.append(space)
        elif isinstance(space, list):
            self.__spaces = self.__spaces + space
        else:
            raise TypeError("str or list of str expected")

    def copy(self):
        return copy(self)

    def deepcopy(self):
        return deepcopy(self)


    def get_spaces(self,bb):
        zl = []
        for each in bb.child('Spaces').children:
            if each.ID in self.zones:
                zl.append(each)
        return zl
    
    
    def check_spaces(self,bb):
        error = []
        error = []
        for each in self.spaces:
            find = False
            for z in bb.child('Spaces').children:
                if z.ID == each:
                    find = True
                    break
            if find ==False:
                error.append(each)
        if len(error) != 0:
            logger.info(f"SpaceList: {self.name}: {error} cannot be found.")
        return error
    
    
# %% Zone
class Zone():
    def __init__(self, ID: str, name: str, origin=Point(0, 0, 0),
                 area=None, coolingLoad=None, heatingLoad=None,
                 latentCoolingLoad=None, latentHeatingLoad=None,
                 OACoolingLoad=None, OAHeatingLoad=None,
                 OAFlowRate=None, unit='m',
                 SAFlowRate=None, RAFlowRate=None,
                 EAFlowRate=None, ESFlowRate=None,SOAFlowRate=None,
                 coolingTemp=26, coolingRH=60,
                 heatingTemp=18, heatingRH=45,
                 fireZone=None, smokeZone=None,
                 conditionType=None):
        self.__ID = ID
        self.__name = name
        self.__origin = origin
        self.__unit = unit
        self.__conditionType = conditionType
        self.area = area
        self.coolingLoad = coolingLoad  # unit:W,冷负荷
        self.heatingLoad = heatingLoad  # unit:W,热负荷
        self.latentCoolingLoad = latentCoolingLoad  # unit:W,潜热冷负荷
        self.latentHeatingLoad = latentHeatingLoad  # unit:W,潜热热负荷
        self.OACoolingLoad = OACoolingLoad  # unit:W,新风冷负荷
        self.OAHeatingLoad = OAHeatingLoad  # unit:W,新风热负荷
        self.OAFlowRate = OAFlowRate  # unit:m3/s,新风量
        self.SAFlowRate = SAFlowRate  # unit:m3/s,送风量
        self.RAFlowRate = RAFlowRate  # unit:m3/s,回风量
        self.EAFlowRate = EAFlowRate  # unit:m3/s,排风量
        self.ESFlowRate = ESFlowRate  # unit:m3/s,排烟量
        self.SOAFlowRate = SOAFlowRate # unit:m3/s,补风量.即排烟系统运作时需要引入的新风量
        self.coolingTemp = coolingTemp
        self.coolingRH = coolingRH
        self.heatingTemp = heatingTemp
        self.heatingRH = heatingRH
        self.fireZone = fireZone
        self.smokeZone = smokeZone
        self.__light = None
        self.__equip = None
        self.__people = None
        self.__infil = None

    @property
    def ID(self):
        return self.__ID

    @property
    def name(self):
        return self.__name

    @property
    def func(self):
        try:
            func = re.findall('_(\D+)', self.__name)[0]
        except:
            func = ""
        return func

    @property
    def unit(self):
        return self.__unit

    @property
    def origin(self):
        return self.__origin

    @property
    def light(self):
        return self.__light

    @property
    def equip(self):
        return self.__equip

    @property
    def people(self):
        return self.__people

    @property
    def infil(self):
        return self.__infil

    @property
    def space(self):
        name = self.ID.split('::')
        return name[0] + '::' + name[1] + '::' + name[2] + '::R' + name[3].split('_')[0][1:]

    @property
    def conditionType(self):
        return self.__conditionType
    
    
    def __dict__(self):
        sDict = {}
        sDict['ID'] = self.__ID
        sDict['name'] = self.__name
        sDict['origin'] = self.__origin.__dict__()
        sDict['unit'] = self.__unit
        sDict['area'] = self.area
        sDict['coolingLoad'] = self.coolingLoad
        sDict['heatingLoad'] = self.heatingLoad
        sDict['latentCoolingLoad'] = self.latentCoolingLoad
        sDict['latentHeatingLoad'] = self.latentHeatingLoad
        sDict['OACoolingLoad'] = self.OACoolingLoad
        sDict['OAHeatingLoad'] = self.OAHeatingLoad
        sDict['OAFlowRate'] = self.OAFlowRate
        sDict['SAFlowRate'] = self.SAFlowRate
        sDict['RAFlowRate'] = self.RAFlowRate
        sDict['EAFlowRate'] = self.EAFlowRate
        sDict['ESFlowRate'] = self.ESFlowRate
        sDict['SOAFlowRate'] = self.SOAFlowRate
        sDict['coolingTemp'] = self.coolingTemp
        sDict['coolingRH'] = self.coolingRH
        sDict['heatingTemp'] = self.heatingTemp
        sDict['heatingRH'] = self.heatingRH
        sDict['fireZone'] = self.fireZone
        sDict['smokeZone'] = self.smokeZone
        try:
            sDict['light'] = self.__light.name
        except:
            sDict['light'] = None
        try:
            sDict['equip'] = self.__equip.name
        except:
            sDict['equip'] = None
        try:
            sDict['people'] = self.__people.name
        except:
            sDict['people'] = None
        try:
            sDict['infil'] = self.__infil.name
        except:
            sDict['infil'] = None
        try:
            sDict['conditionType'] = self.__conditionType
        except:
            sDict['conditionType'] = None
        return sDict

    def set_name(self, name):
        logger.info(f"Space: {self.ID}: name change from \'{self.name}\' to \'{name}\'.")
        self.__name = name

    def cal_floor_area():
        pass

    def set_light(self, light: Light):
        self.__light = light

    def set_equip(self, equip: Equip):
        self.__equip = equip

    def set_people(self, people: People):
        self.__people = people

    def set_infil(self, infil: Infil):
        self.__infil = infil

    def set_conditionType(self, cond):
        self.__conditionType = cond

    def copy(self):
        return copy(self)

    def deepcopy(self):
        return deepcopy(self)


class ZoneList():
    def __init__(self,ID:str, name: str, zones: list):
        self.__ID = ID
        self.__name = name
        self.__zones = zones

    @property
    def ID(self):
        return self.__ID
    
    @property
    def name(self):
        return self.__name

    @property
    def zones(self):
        return self.__zones

    def __dict__(self):
        sDict = {}
        sDict['ID'] = self.__ID
        sDict['name'] = self.__name
        try:
            sDict['zones'] = [zone.__dict__() for zone in self.zones]
        except:
            sDict['zones'] = self.zones
        return sDict

    def add_zone(self, zone):
        if isinstance(zone, str):
            self.__zones.append(zone)
        elif isinstance(zone, list):
            self.__zones = self.__zones + zone
        else:
            raise TypeError("str or list of str expected")
        
    def copy(self):
        return copy(self)

    def deepcopy(self):
        return deepcopy(self)
    
    
    def get_zones(self,bb):
        zl = []
        for each in bb.child('Zones').children:
            if each.ID in self.zones:
                zl.append(each)
        return zl
    
    
    def check_zones(self,bb):
        error = []
        for each in self.zones:
            find = False
            for z in bb.child('Zones').children:
                if z.ID == each:
                    find = True
                    break
            if find ==False:
                error.append(each)
        if len(error) != 0:
            logger.info(f"ZoneList: {self.name}: {error} cannot be found.")
        return error
  

# %% Obstacle
class Obstacle(Cube):
    def __init__(self, bottom=None, height=1, unit='m'):
        super().__init__(bottom, height, unit)
        self._ID = None
        self._name = None
        self._type = 'Obstacle'
        self._construction = None
        self._adjacentSpace = None

    @property
    def ID(self):
        return self._ID

    @property
    def name(self):
        return self._name

    @property
    def type(self):
        return self._type
    
    @property
    def construction(self):
        return self._construction

    @property
    def adjacentSpace(self):
        return self._adjacentSpace
    
    def __dict__(self):
        sDict = {}
        sDict['bottom'] = []
        for p in self._bottom:
            sDict['bottom'].append(p.__dict__())
        sDict['height'] = self.height
        sDict['unit'] = self._unit
        sDict['ID'] = self._ID
        sDict['name'] = self._name
        sDict['type'] = self._type
        sDict['construction'] = self._construction
        sDict['adjacentSpace'] = self._adjacentSpace
        return sDict

    def set_ID(self, ID):
        self._ID = ID

    def set_name(self, name):
        self._name = name

    def set_construction(self, construction):
        self._construction = construction

    def set_adjacentSpace(self, adjacentSpace):
        self._adjacentSpace = adjacentSpace


class Column(Obstacle):
    def __init__(self, bottom=None, height=1, unit='m'):
        super().__init__(bottom, height, unit)
        self._type = 'Column'


class Beam(Obstacle):
    def __init__(self, bottom=None, height=1, unit='m'):
        super().__init__(bottom, height, unit)
        self._type = 'Beam'


# %% Stair and Escalator
class Stair(Cube):
    def __init__(self, bottom=None, height=1, unit='m'):
        super().__init__(bottom, height, unit)
        self._ID = None
        self._name = None
        self._type = 'Stair'

    @property
    def ID(self):
        return self._ID

    @property
    def name(self):
        return self._name

    @property
    def type(self):
        return self._type


    def __dict__(self):
        sDict = {}
        sDict['bottom'] = []
        for p in self._bottom:
            sDict['bottom'].append(p.__dict__())
        sDict['height'] = self.height
        sDict['unit'] = self._unit
        sDict['ID'] = self._ID
        sDict['name'] = self._name
        sDict['type'] = self._type
        return sDict

    def set_ID(self, ID):
        self._ID = ID

    def set_name(self, name):
        self._name = name


class Escalator(Cube):
    def __init__(self, bottom=None, height=1, unit='m'):
        super().__init__(bottom, height, unit)
        self._ID = None
        self._name = None
        self._type = 'Escalator'

    @property
    def ID(self):
        return self._ID

    @property
    def name(self):
        return self._name

    @property
    def type(self):
        return self._type


    def __dict__(self):
        sDict = {}
        sDict['bottom'] = []
        for p in self._bottom:
            sDict['bottom'].append(p.__dict__())
        sDict['height'] = self.height
        sDict['unit'] = self._unit
        sDict['ID'] = self._ID
        sDict['name'] = self._name
        sDict['type'] = self._type
        return sDict

    def set_ID(self, ID):
        self._ID = ID

    def set_name(self, name):
        self._name = name

# %% Wing
class Wing():
    pass


# %% Building
class Building():
    def __init__(self, ID, name, site, btype):
        self.__ID = ID
        self.__name = name
        self.__site = site
        self.__type = btype

    @property
    def name(self):
        return self.__name

    @property
    def ID(self):
        return self.__ID

    @property
    def site(self):
        return self.__site

    @property
    def type(self):
        return self.__type

    def __dict__(self):
        sDict = {}
        sDict['ID'] = self.__ID
        sDict['name'] = self.__name
        sDict['site'] = self.__site
        sDict['type'] = self.__type
        return sDict

    def set_site(self, site: str):
        self.__site = site

    def copy(self):
        return copy(self)

    def deepcopy(self):
        return deepcopy(self)
