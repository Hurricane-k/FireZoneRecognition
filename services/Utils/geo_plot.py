# -*- coding: utf-8 -*-
"""
Created on Mon Apr 10 17:02:00 2023

@author: gu
"""

#%% 载入所需要的包
from services.DataStructure.baseGeo import *
from services.DataStructure.buildingDS import *
from services.DataStructure.bemBody import *
import matplotlib.pyplot as plt

from shapely.ops import unary_union
from shapely import Polygon as SPolygon
import logging


logger = logging.getLogger('main.geo_plot')



# %% 功能函数
# two-dimensional drawing


def text_plot(x, y, text, figsize=(20, 8)):
    plt.figure(figsize)


def polygon_plot(OutputPath, show_room, floors_num, figsize=(20, 8), set_color='b'):
    # x=[]
    # y=[]
    # for item in polygon_list:
    #     x += item.exterior.xy[0]
    #     y += item.exterior.xy[1]
    # x,y = polygon.exterior.xy
    # plt.figure(figsize = (10,8))
    plt.figure(figsize=(30, 15))
    for roomname in show_room.index:
        polygon = show_room['room polygon'][roomname]
        try:
            x, y = polygon.exterior.xy
        except:
            continue
        plt.plot(x, y, set_color)
        # 几何质心
        center = polygon.centroid
        if polygon.intersects(center):
            texts = plt.text(center.x, center.y, roomname, rotation=0, horizontalalignment='center',
                             verticalalignment='center', wrap=True, fontdict={'size': '10', 'color': 'black'})
        else:
            texts = plt.text(x[0], y[0], roomname, rotation=0, horizontalalignment='center', verticalalignment='center',
                             wrap=True, fontdict={'size': '10', 'color': 'black'})
        plt.title('Exterior of Floor ' + str(floors_num))
        plt.savefig(OutputPath + '\Floor' + str(floors_num) + '.png')
    return


# room plotting
def room_polygon_plot(polygon, room_name, figsize=(10, 8), set_color='b'):
    x, y = polygon.exterior.xy
    plt.plot(x, y, set_color)
    plt.title('Exterior of Room ' + str(room_name))
    # plt.savefig(OutputPath + '\Floor' + str(floors_num) + '.png')
    plt.show()
    return


# polygon union    
def union(shape_list):
    """
    # 将多个polygon组合成一个polygon
    union a list of shape for displaying

    Parameters
    ----------
    shape_list : list
        DESCRIPTION.

    Returns
    -------
    union_shape : MultiPolygon
        unioned MultiPolygon.

    """
    union_shape = shape_list[0]
    for shape in shape_list[1:]:
        union_shape = union_shape.union(shape)
    return union_shape


# %% bembody 绘图函数
def plot(obj, color='b',fill = None):
    x = []
    y = []
    for p in obj.shell:
        x.append(p.x)
        y.append(p.y)
    x.append(x[0])
    y.append(y[0])
    plt.plot(x, y, color)
    if fill != None:
        pass


def plot_point_list(lst, color='b'):
    x = []
    y = []
    for p in lst:
        x.append(p.x)
        y.append(p.y)
    x.append(x[0])
    y.append(y[0])
    plt.plot(x, y, color)


def draw_space_from_bembody(bb, spaceID, label=True, color='b', fill = None):
    s = bb.child('Spaces').search_id(spaceID)
    flst = []
    for k,each in bb.child('Surfaces').children.items():
        if each.space == spaceID:
            if each.type == 'Floor':
                flst.append(each)
    #####以下代码作为内部布尔运算开发出来之前的替代函数
    polygons = []
    for each in flst:
        plst = []
        for p in each.shell:
            plst.append((p.x, p.y))
        polygon = SPolygon(plst)
        # 这里去除线段和点等面积为0的多边形
        if polygon.area != 0:
            # 设置缓冲区可以平滑区域外边界
            polygons.append(polygon.buffer(0))

    # 如果区域只包含线或者点，则报warning，重新添加所有的polygon
    if polygons == []:
        logger.info(f"{spaceID} only contains lines or points!")
        for each in flst:
            plst = []
            for p in each.shell:
                plst.append((p.x, p.y))
            polygon = SPolygon(plst)
            polygons.append(polygon.buffer(0))

    unit = p.unit
    n = p.n
    r = unary_union(polygons)
    u = list(r.exterior.coords)
    c = r.centroid
    if u != []:
        # 注意这里有考虑相对坐标问题
        ff = Polygon([Point(p[0], p[1], unit=unit, n=n) + s.origin for p in u])
        plot(ff, color=color)
        if label == True:
            plt.text(c.x, c.y, spaceID, rotation=0,
                     verticalalignment='center',
                     horizontalalignment='center',
                     fontdict={'size': '10', 'color': 'black'})


def draw_zone_from_bembody(bb, zoneID, label=True, color='b'):
    s = bb.child('Zones').search_id(zoneID)
    flst = []
    for k,each in bb.child('Surfaces').children.items():
        if each.zone == zoneID:
            if each.type == 'Floor':
                flst.append(each)
    #####以下代码作为内部布尔运算开发出来之前的替代函数
    polygons = []
    if len(flst) != 0:
        for each in flst:
            plst = []
            for p in each.shell:
                plst.append((p.x, p.y))
            polygon = SPolygon(plst)
            if polygon.area != 0:
                # # 检查自相交多边形
                # if polygon.is_valid:
                #     ls = polygon.exterior
                #     mls = unary_union(ls)
                #     mp = list(polygonize(mls))
                #     polygons = polygons + mp
                # else:
                polygons.append(polygon)

    unit = p.unit
    n = p.n
    r = unary_union(polygons)
    u = list(r.exterior.coords)
    c = r.centroid
    if u != []:
        # 注意这里有考虑相对坐标问题
        try:
            ff = Polygon([Point(p[0], p[1], unit=unit, n=n) + s.origin for p in u])
        except:
            s.origin.change_unit_to('m')
            ff = Polygon([Point(p[0], p[1], unit=unit, n=n) + s.origin for p in u])
        plot(ff, color=color)
        if label == True:
            plt.text(c.x, c.y, spaceID, rotation=0,
                     verticalalignment='center',
                     horizontalalignment='center',
                     fontdict={'size': '10', 'color': 'black'})
            
    
def draw_floorplan_from_bembody(bb,floor,fireWall = True,ob = False,label = True):
    flst = []
    for k,each in bb.child('Spaces').children.items():
        if floor in each.ID:
            flst.append(each.ID)
    if len(flst) == 0:
        logger.info(f'{floor} can not be found in this Project.')
    # 绘制房间
    for each in flst:
        draw_space_from_bembody(bb, each, label=label)
    # 绘制防火墙
    if fireWall == True:
        for k,each in bb.child('Surfaces').children.items():
            if (each.isFireWall == True) and (floor in each.ID):
                plot_point_list(each.shell, color='r')
                # 绘制障碍物
    if ob == True:
        for k,each in bb.child('Obstacles').children.items():
            if floor in each.ID:
                plot_point_list(each.bottom, color='b')
    plt.axis('equal')
    plt.show()


def draw_certain_space_with_floorplan_from_bembody(bb, spaceID, slabel=True):
    fig = plt.figure()
    floor = spaceID.split('::')[0]
    flst = []
    cflst = [] # 为了让目标房间完整，所以需要最后绘制
    for k,each in bb.child('Spaces').children.items():
        if floor in each.ID:
            if each.ID != spaceID:
                flst.append(each.ID)
            else:
                cflst.append(each.ID)
    if len(flst) == 0 and len(cflst):
        logger.error(f'{floor} can not be found in this Project.')
    # 绘制房间
    for each in flst:
        try:
            draw_space_from_bembody(bb, each, label=False)
        except:
            logger.error(f"{each} can't be plot!")
    for each in cflst:
        try:
            draw_space_from_bembody(bb, each, label=slabel, color='r')
        except:
            logger.error(f"{each} can't be plot!")
    plt.axis('equal')
    return fig



def draw_zones_with_floorplan_from_bembody(bb, zones, slabel=False):
    fig = plt.figure()
    floor = zones[0].split('::')[0]
    flst = []
    cflst = [] # 为了让目标房间完整，所以需要最后绘制
    for k,each in bb.child('Spaces').children.items():
        if floor in each.ID:
            flst.append(each.ID)
    for k,each in bb.child('Zones').children.items():
        if each.ID in zones:
            cflst.append(each.ID)            
    if len(flst) == 0 and len(cflst):
        logger.error(f'{floor} can not be found in this Project.')
    # 绘制房间
    for each in flst:
        try:
            draw_space_from_bembody(bb, each, label=False)
        except:
            logger.error(f"{each} can't be plot!")
    for each in cflst:
        try:
            draw_zone_from_bembody(bb, each, label=slabel, color='r')
        except:
            logger.error(f"{each} can't be plot!")
    plt.axis('equal')
    return fig




