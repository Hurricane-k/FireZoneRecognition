#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Nov 1 14:16:50 2022

from xml

@author: gu jiefan
"""

#%% 库文件加载
import xml.etree.ElementTree as ET #载入ElementTree
from io import StringIO
import pypinyin as py
import logging
from services.DataStructure.buildingDS import *
from services.DataStructure.bemBody import *
from services.DataStructure.baseGeo import * 
from services.DataStructure.schedule import *
from services.Utils.os import randid

logger = logging.getLogger('fromXML')
#%% 读入写出函数
def from_gbxml(XmlPath, Address=None):
    '''
    将XML文件转为自己数据格式
    Parameters
    ----------
    XmlPath : string
        XML文件路径. 
    Address : string, optional
        强制转换地址. The default is None.
    Returns
    -------
    None.

    '''
    #gbxml文件读取
    global ns
    ns = '{http://www.gbxml.org/schema}'
    tree = ET.parse(XmlPath)
    root = tree.getroot()

    # 地址解析
    if Address == None:
        try:
            Address = root.find(f'{ns}Campus/{ns}Location/{ns}Name').text
        except:
            Address = 'Shanghai'
            logger.warning('No address, set address to Fuzhou.')
    Address = Address.split(',')[0]
    if u'\u4e00' <= Address <= u'\u9fff':
        #处理中文
        Address = ''.join(i for i in py.lazy_pinyin(Address))
    Address = Address.upper()
    
    # 创建bemProject
    bb = BemBody()
    # 添加建筑
    buildings = Buildings()
    buildings.add(Building(randid(),
                           root[0][1].attrib['id'],
                           Address,
                           root[0][1].attrib['buildingType']))
    bb.add(buildings)
    # 添加房间(xml中有可能包含light等信息)
    spaces = Spaces()
    lights = Lights()
    peoples = Peoples()
    equips = Equips()
    infils = Infils()
    for s in root.findall(f'{ns}Campus/{ns}Building/{ns}Space'):
        space,light,people,equip,infil = get_space(s)
        spaces.add(space)
        if light!=None:
            lights.add(light)
        if people!=None:
            peoples.add(people)
        if equip!=None:
            equips.add(equip)
        if infil!=None:
            infils.add(infil)            
    bb.add(spaces)
    bb.add(lights)
    bb.add(peoples)
    bb.add(equips)
    bb.add(infils)
    #添加surface
    surfaces = Surfaces() 
    for s in root.findall(f'{ns}Campus/{ns}Surface'):
        surfaces.add(get_surface(s))
    bb.add(surfaces)
    # 添加门窗
    windowDoors = WindowDoors() 
    for wd in root.findall(f'{ns}Campus/{ns}Surface/{ns}Opening'):
        windowDoor = get_window_door(wd)
        #寻找基面
        #baseSur = surfaces.search_id(windowDoor.baseSurface)
        #根据基面设置外部条件
        #windowDoor.set_outsideBoundaryCondition(baseSur.outsideBoundaryCondition)
        #windowDoor.set_sunExposure(baseSur.sunExposure)
        #windowDoor.set_windExposure(baseSur.windExposure)
        #windowDoor.set_adjacentSpace(baseSur.adjacentSpace)
        windowDoors.add(windowDoor)
    bb.add(windowDoors)
    return bb

#%% 功能函数
# 在xml中找到space并生成space
def get_space(s):
    space = Space(s.attrib.get('id'),
                  s.find(f'{ns}Name').text,
                  area = float(s.find(f'{ns}Area').text),
                  volume = float(s.find(f'{ns}Volume').text))
    space.set_conditionType(s.attrib.get('conditionType'))
    #load schedule from xml
    light = Light(space.ID+'_Light',space.ID+'_Light',s.attrib.get('lightScheduleIdRef'),
                  float(s.find(f'{ns}LightPowerPerArea').text),
                  unit = s.find(f'{ns}LightPowerPerArea').attrib['unit'])
    people = People(space.ID+'_People',space.ID+'_People', s.attrib.get('peopleScheduleIdRef'),
                  float(s.find(f'{ns}PeopleNumber').text),
                  unit = s.find(f'{ns}PeopleNumber').attrib['unit'])
    equip = Equip(space.ID+'_Equip',space.ID+'_Equip', s.attrib.get('equipmentScheduleIdRef'),
                  float(s.find(f'{ns}EquipPowerPerArea').text),
                  unit = s.find(f'{ns}EquipPowerPerArea').attrib['unit'])
    infil = None
    change_zonepare_unit(light)
    change_zonepare_unit(people)
    change_zonepare_unit(equip)
    space.set_light(light)
    space.set_people(people)
    space.set_equip(equip)
    space.set_infil(infil)
    return space,light,people,equip,infil


def change_zonepare_unit(zonePara):
    unitDict = {'NumberOfPeople':'People','PeoplePerSquareFoot':'People/Area',
                'WattPerSquareFoot':'Watts/Area'}
    try:
        if zonePara.unit == 'WattPerSquareFoot':
            zonePara.value = 0.0929 * zonePara.value # 1 ft2 = 0.0929 m2
        zonePara.unit=unitDict[zonePara.unit]
    except:pass
    
   
# 在xml中找到surface并生成surface  
def get_surface(s):
    # 获取坐标
    plst = get_points(s)
    # 根据表面类型和坐标生成Surface
    surface = SurfaceFactory().create_surface(s.attrib.get('surfaceType'),
                                              shell = plst)
    # set ID&name
    surface.set_ID(s.attrib.get('id'))
    surface.set_name(s.find(f'{ns}Name').text)
    # set air wall type
    if s.attrib.get('surfaceType') == 'Air':
        if 'Ceil' in surface.ID:
            surface.set_type('Floor')
        elif 'Wall' in surface.ID:
            surface.set_type('Wall')
    # 如果xml里没有防火墙信息也可以运行
    try:
        if s.attrib.get('isFirewall').upper() == 'TRUE':
            surface.set_isFireWall(True)
    except:
        pass

    # 获取相邻空间
    adjacentSpace = [item.attrib['spaceIdRef'] for item in s.findall(f'{ns}AdjacentSpaceId')]
    # 内墙
    if len(adjacentSpace) == 2:
        surface.set_outsideBoundaryCondition('Zone')
        surface.set_adjacentSpace(adjacentSpace[1])
    return surface

# 在xml中找到门窗并生成window、door 
def get_window_door(wd):
    plst = get_points(wd)
    if 'Window' in wd.attrib.get('openingType'):
        subsurface = Window(shell = plst)
    elif 'Door' in wd.attrib.get('openingType'):
        subsurface = Door(shell = plst)
    # set ID&name
    subsurface.set_ID(wd.attrib.get('id'))
    subsurface.set_name(wd.find(f'{ns}Name').text)
    return subsurface





# 在xml中找到对象的坐标
def get_points(s):
    plst = []
    for p in s.findall(f'{ns}PlanarGeometry/{ns}PolyLoop/{ns}CartesianPoint'):
        coords = p.findall(f'{ns}Coordinate')
        point = Point(float(coords[0].text),
                      float(coords[1].text),
                      float(coords[2].text),
                      unit = 'm',n = 4)
        plst.append(point)  
    return plst
        