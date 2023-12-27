#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Nov  1 17:09:49 2022

This file is a collection of all functions to deal with geometry problems.

@author: gu
"""
import numpy as np
from services.DataStructure.baseGeo import *


def kscale(mat,k):
    return np.multiply(mat, np.mat([[k,0,0,0],[0,k,0,0],[0,0,k,0],[0,0,0,1]]))
  
# 用于点和向量的整体单位换算  
def pscale(mat,k):
    return np.multiply(mat, np.mat([k,k,k,1]).T)
     
    
def len_vector(vector):
    return np.linalg.norm(vector)
    
def nominalize_vector(vector):
    return vector/np.linalg.norm(vector)


def get_normal_vector(obj):
    if type(obj[0]) == list:
        
        return
    else:
        return (-obj[1],obj[0])


def get_angle(v,v0=(1,0,0)):
    v = np.array(v)
    v0 = np.array(v0)
    cosangle = v.dot(v0)/(np.linalg.norm(v) * np.linalg.norm(v0))
    if np.cross(v,v0)<0:
        return np.arccos(cosangle)*180/np.pi
    else:
        return -np.arccos(cosangle)*180/np.pi


def line_expression(vertex1, vertex2):
    '''
    计算直线表达式
    param vertex1: 前一个顶点
    param vertex2: 后一个顶点
    return (type, param): 返回直线的类别及其描述参数
    '''
    x1 = vertex1[0]
    y1 = vertex1[1]
    x2 = vertex2[0]
    y2 = vertex2[1]
    
    if x1==x2:
        return (0, x1)      # 0-垂直直线
    if y1==y2:              
        return (1, y1)      # 1-水平直线
    else:
        k = (y1-y2)/(x1-x2)
        b = y1 - k*x1
        return (2, k, b)    # 2-倾斜直线
    

def anticlockwise(plist):
    return plist


def clockwise(plist):
    return plist    


def convex_judge(vertexes):
    '''
    判断是否为凸多边形
    param vertexes: 构成多边形的所有顶点坐标列表，如[[0，0], [50, 0], [0, 50]]
    return convex: 布尔类型，为True说明该多边形为凸多边形，否则为凹多边形
    '''
    # 默认为凸多边形
    convex = True   
    
    # 多边形至少包含三个顶点
    l = len(vertexes)
    if l<3:
        raise ValueError("多边形至少包含三个顶点！")
    
    # 对每两个点组成的直线做判断
    for i in range(l):
        pre = i
        nex = (i+1)%l
        
        # 得到直线
        line = line_expression(vertexes[pre], vertexes[nex])
        
        # 计算所有点和直线的距离（可能为正也可能为负）
        if line[0]==0:
            offset = [vertex[0]-vertexes[pre][0] for vertex in vertexes]
        elif line[0]==1:
            offset = [vertex[1]-vertexes[pre][1] for vertex in vertexes]
        else:
            k, b = line[1], line[2]
            offset = [k*vertex[0]+b-vertex[1] for vertex in vertexes]
        
        # 计算两两距离的乘积，如果出现负数则存在两个点位于直线两侧，因此为凹多边形
        for o in offset:
            for s in offset:
                if o*s<0:
                    convex = False
                    break
            if convex==False:
                break
                    
        if convex==False:
            break
    return convex()


def get_area(vertices):
    '''
    计算多边形面积
    ----------
    surface : eppy.bunch_subclass.EpBunch
        idf的一个平面坐标

    Raises
    ------
    Exception
        DESCRIPTION.

    Returns
    -------
    area : float
       平面面积
    '''
    area = 0
    if(len(vertices)<3):
         raise Exception("Error:The vertices of poltgon are less than three.")
    for i in range(1,len(vertices)-1):
        v1=list(np.array(vertices[i])-np.array(vertices[0]))
        v2=list(np.array(vertices[i+1])-np.array(vertices[0]))
        triArea=np.cross(v1,v2)/2
        area += triArea
    area=np.linalg.norm(area)
    return area
    

def poly_area(x,y):
    '''
    np.roll(y,1)沿着给定轴滚动数组元素。超出最后位置的元素将会滚动到第一个位置
    x.dot(y) 等价于 np.dot(x,y) ———x是m × n 矩阵 ，y是n×m矩阵，则x.dot(y) 得到m×m矩阵。
    np.abs()--求绝对值
    '''
    return 0.5*np.abs(np.dot(x,np.roll(y,1))-np.dot(y,np.roll(x,1)))


def get_cos(v1,v2):
    return v1.dot(v2)/(np.linalg.norm(v1)*np.linalg.norm(v2))


def get_sin(v1,v2):
    cross = np.cross(v1,v2)
    if cross.sum() >= 0:
        return np.linalg.norm(cross)/(np.linalg.norm(v1)*np.linalg.norm(v2))
    else:
        return -np.linalg.norm(cross)/(np.linalg.norm(v1)*np.linalg.norm(v2))
        

def get_Rz(vold,vnew):
    cos = get_cos(vold,vnew)
    sin = get_sin(vold,vnew)
    return np.mat([[cos,-sin,0,0],[sin,cos,0,0],[0,0,1,0],[0,0,0,1]])
    

def get_Rz_rotation(p,vold,vnew):
    Rz = get_Rz(vold,vnew)
    return Rz.dot(p)


def get_2dline_para(p1coords,p2coords):
    p1 = np.array(p1coords)
    p2 = np.array(p2coords)
    r = np.sqrt(((p1-p2)**2).sum())
    a = (p2[1]-p1[1])/r
    b = -(p2[0]-p1[0])/r
    return np.array([a,b,-a*p1[0]-b*p1[1]])

