#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Nov 1 14:14:46 2022

This is the data structure about building geometry.

@author: gu jiefan
"""
import numpy as np
from copy import copy, deepcopy
from services.Utils import geo
import logging

logger = logging.getLogger('geo')
#%% Point
class Point():
    '''
    Class of point
    ---
    Parameters
    ---
    x,y,z values. If z is not provided, 0 is settled.
    
    Attributes
    ---
    x, y, z : float
        coordinate values
    coords : tuple
    unit: string 
        the unit of point value. default: 'mm'
        only support : km,m,dm,cm,mm
    
    Functions
    ---
    
    '''
    def __init__(self, *args, unit = 'mm', n = 0):
        if len(args) < 2:
            raise TypeError(f"Point takes at least 2 arguments ({len(args)} given)")
        if len(args) > 3:
            raise TypeError(f"Point takes at most 3 arguments ({len(args)} given)")
        if len(args) == 2:
            self.__mat = np.mat([round(args[0], n),
                                   round(args[1], n),
                                   round(0, n),
                                   1]).T
            logger.info("set Point.z = 0")
        else:
            self.__mat = np.mat([round(args[0], n),
                                   round(args[1], n),
                                   round(args[2], n),
                                   1]).T
        self.__unit = unit.lower()
        self.__n = n
        
    @property
    def x(self):
        return self.__mat[0,0]

    @property
    def y(self):
        return self.__mat[1,0]
    
    @property
    def z(self):
        return self.__mat[2,0]
    
    @property
    def coords(self):
        return (float(self.x), float(self.y), float(self.z))    

    @property
    def mat(self):
        return self.__mat
    
    @property
    def unit(self):
        return self.__unit
    
    @property
    def n(self):
        return self.__n
    
    
    def change_unit_to(self, tounit = 'mm'):
        # change unit, default change to mm
        # definit:km,m,dm,cm,mm
        unitDict = {'km':6,'m':3,'dm':2,'cm':1,'mm':0}
        try:
            unitDict[tounit.lower()]
        except:
            raise TypeError(f"Point unit should be in [km,m,dm,cm,mm] ({tounit} given)")
        else:
            if tounit.lower() == self.__unit:
                logger.info(f"current unit is {self.unit},don't need to change.")
            else:
                k = 10 ** (unitDict[self.__unit] - unitDict[tounit.lower()])
                self.__mat = geo.pscale(self.__mat,k)
                self.__unit = tounit.lower() 
        
    
    def move_by(self, vector):
        # move self by vector 
        if isinstance(vector, Vector):
            pass
        else:
            if len(vector) < 2:
                raise TypeError(f"move vector must take at least 2 arguments ({len(vector)} given)")
            elif len(vector) > 3:
                raise TypeError(f"move vector must take at most 3 arguments ({len(vector)} given)")
            elif len(vector) == 2:
                vector = Vector(vector[0],vector[1],0)
            else:
                vector = Vector(vector[0],vector[1],vector[2])
        if vector.unit != self.unit:
            vector.change_unit_to(self.unit)
        self.__mat = self.__mat + vector.mat
    
    
    def intersects(self, obj):
        if isinstance(obj, Point):
            if self == obj: return True
            else: return False
        elif isinstance(obj, LineSegment):
            if LineSegment(obj.p1,self).length +\
                LineSegment(self, obj.p2).length ==\
                    LineSegment(obj.p1,obj.p2).length: 
                return True
            else: return False
        elif isinstance(obj, MultiLineSegment):
            j = False
            for l in obj.lines:
                if self.intersects(l):
                    j = True
                    break
            return j
        elif isinstance(obj, Polygon):
            # get project point
            p = self.projected_to(obj)
            # On Plane
            if self == p:
                pass
            else: return False
             
    
    
    def projected_to(self, obj):
        # return project point of point on given polygon or line.
        if isinstance(obj, Point):
            return obj
        elif isinstance(obj, LineSegment):
            v1 = Vector(obj.p1, self)
            v2 = obj.unitVector
            dot = v1*v2
            return obj.p1 + dot*v2
        elif isinstance(obj, MultiLineSegment):
            plst = []
            for l in obj.lines:
                plst.append(self.projected_to(l))
            return plst
        elif isinstance(obj, Polygon):
            plane = obj.get_planeC()
            return self - (plane.dot(self.mat)[0,0])*Vector(plane[0,0],
                                                            plane[0,1],
                                                            plane[0,2],
                                                            unit = self.unit)
    
    
    def get_symmetric_point(self,obj):
        # return symmetric point of point to given point ,line or polygon
        if isinstance(obj, Point):
            return obj + Vector(self,obj)
        elif isinstance(obj, LineSegment):
            v1 = Vector(obj.p1, self)
            v2 = obj.unitVector
            return obj.p1 + ((v1*v2)*2)*v2
        elif isinstance(obj, MultiLineSegment):
            plst = []
            for l in obj.lines:
                plst.append(self.get_symmetric_point(l))
            return plst
        elif isinstance(obj, Polygon):
            plane = obj.get_planeC()
            return self - (plane.dot(self.mat)[0,0]*2)*Vector(plane[0,0],
                                                            plane[0,1],
                                                            plane[0,2],
                                                            unit = self.unit)
    
    # todo
    def distance(self,obj):
        # return distance of point to given point ,line or polygon
        if isinstance(obj, Point):
            return np.linalg.norm(self.__mat - obj.__mat)
        elif isinstance(obj, LineSegment):
            return (Vector(obj.p1, self)@obj.vector)/obj.length
        elif isinstance(obj, MultiLineSegment):
            d = 0
            for l in obj.lines:
                if self.distance(l) < d:d = self.distance(l)
            return d
        # TODO
        elif isinstance(obj, Polygon):
            d = obj.get_planeC().dot(self.mat)[0,0]
            # 点在平面上
            if d == 0:
                return d
            else:
                return d
            
            
    def change_mat_to(self,newmat):
        self.__mat = newmat
        
        
    def copy(self):
        return copy(self)
    
    
    def deepcopy(self):
        return deepcopy(self)
    

    def __dict__(self):
        return {'coords':self.coords, 'unit':self.unit, 'n':self.n}
     

    def __round__(self,n = 0):
        self.__n = n
        self.__mat = np.mat([round(self.x, n),
                               round(self.y, n),
                               round(self.z, n),
                               1]).T
        
        
    def __add__(self, other):
        '''
        p1 + p2 = (p1x + p2x, p1y + p2y, p1z + p2x) 
        if the units of p1 and p2 are the same return in the same unit.
        else return in mm
        '''
        if self.unit == other.unit:
            return Point(self.x + other.x, self.y + other.y, self.z + other.z,
                         unit = self.unit, n = max(self.n, other.n))
        else:
            p1 = self.copy()
            p1.change_unit_to()
            p2 = other.copy()
            p2.change_unit_to()
            n = max(p1.n, p2.n)
            return Point(p1.x + p2.x, p1.y + p2.y, p1.z + p2.z, n = n)


    def __sub__(self, other):
        '''
        p1 - p2 = (p1x - p2x, p1y - p2y, p1z - p2x) 
        if the units of p1 and p2 are the same return in the same unit.
        else return in mm
        '''
        if self.unit == other.unit:
            return Point(self.x - other.x, self.y - other.y, self.z - other.z,
                         unit = self.unit, n = max(self.n, other.n))
        else:
            p1 = self.copy()
            p1.change_unit_to()
            p2 = other.copy()
            p2.change_unit_to()
            n = max(p1.n, p2.n)
            return Point(p1.x - p2.x, p1.y - p2.y, p1.z - p2.z, n = n)


    def __mul__(self, k):
        '''
        p1 * k = (p1x * k, p1y * k, p1z * k) 
        '''
        if isinstance(k,int) or isinstance(k,float):
            return Point(self.x * k, self.y * k, self.z * k, unit = self.unit, n = self.n)
        else:
            raise TypeError("int or float expected")
            
            
    def __rmul__(self, k):
        return Point.__mul__(self,k)
    

    def __truediv__(self, k):
        '''
        p1 / k = (p1x / k, p1y / k, p1z / k) 
        '''
        if isinstance(k,int) or isinstance(k,float):
            if k == 0:
                raise TypeError("can't divided by 0")
            else:
                return Point(self.x / k, self.y / k, self.z / k, unit = self.unit, n = self.n)
        else:
            raise TypeError("int or float expected")
        
            
    def __eq__(self, other):
        # p1 == p2
        if self.unit == other.unit:
            if self.coords == other.coords: return True
            else: return False
        else:
            p = self.copy()
            p.change_unit_to(other.unit)
            if p.coords == other.coords: return True
            else: return False


#%% Vector
class Vector():
    '''
    Class of vector
    ---
    Parameters
    ---
    x,y,z values. If z is not provided, 0 is settled.
    
    Attributes
    ---
    coords : tuple
    unit: string 
        the unit of point value. default: 'mm'
        only support : km,m,dm,cm,mm
    
    Functions
    ---
    
    '''
    def __init__(self, *args, unit = 'mm', n = 0):
        if len(args) < 2:
            raise TypeError(f"Vector takes at least 2 arguments ({len(args)} given)")
        if len(args) > 3:
            raise TypeError(f"Vector takes at most 3 arguments ({len(args)} given)")
        if len(args) == 2:
            if isinstance(args[0],Point) and isinstance(args[1],Point):
                n = max(args[0].n,args[1].n)
                if args[0].unit == args[1].unit:
                    self.__mat = np.mat([round(args[1].x - args[0].x, n),
                                           round(args[1].y - args[0].y, n),
                                           round(args[1].z - args[0].z, n),
                                           0]).T
                else:
                    args[0].change_unit_to()
                    args[1].change_unit_to()
                    self.__mat = np.mat([round(args[1].x - args[0].x, n),
                                           round(args[1].y - args[0].y, n),
                                           round(args[1].z - args[0].z, n),
                                           0]).T   
            else:   
                self.__mat = np.mat([round(args[0], n),
                                       round(args[1], n),
                                       round(0, n),
                                       0]).T
                logger.info("set Vector.z = 0")
        else:
            self.__mat = np.mat([round(args[0], n),
                                   round(args[1], n),
                                   round(args[2], n),
                                   0]).T
        self.__unit = unit.lower()
        self.__n = n


    @property
    def mat(self):
        return self.__mat
        
    @property
    def coords(self):
        return (self.x, self.y, self.z)    
    
    @property
    def x(self):
        return self.__mat[0,0]

    @property
    def y(self):
        return self.__mat[1,0]
    
    @property
    def z(self):
        return self.__mat[2,0]
    
    @property
    def unit(self):
        return self.__unit
    
    @property
    def norm(self):
        return np.linalg.norm(self.__mat)

    @property
    def n(self):
        return self.__n
    
        
    def copy(self):
        return copy(self)
    
    
    def deepcopy(self):
        return deepcopy(self)

    
    def change_unit_to(self, tounit = 'mm'):
        # change unit, default change to mm
        # definit:km,m,dm,cm,mm
        unitDict = {'km':6,'m':3,'dm':2,'cm':1,'mm':0}
        try:
            unitDict[tounit.lower()]
        except:
            raise TypeError(f"Vector unit should be in [km,m,dm,cm,mm] ({tounit} given)")
        else:
            if tounit.lower() == self.__unit:
                logger.info(f"current unit is {self.unit},don't need to change.")
            else:
                k = 10 ** (unitDict[self.__unit] - unitDict[tounit.lower()])
                self.__mat = geo.pscale(self.__mat,k)
                self.__unit = tounit.lower()
    
    
    def normalised(self):
        if self.norm == 0:self.__mat = np.mat([0,0,0,0]).T
        else: self.__mat = self.__mat/self.norm
    
    
    def get_norm_vector(self):
        v = self.copy()
        v.normalised()
        return v
 

    def __round__(self,n = 0):
        self.__n = n
        self.__mat = np.mat([round(self.x, n),
                               round(self.y, n),
                               round(self.z, n),
                               0]).T
        
    def __add__(self, other):
        '''
        p1 + p2 = (p1x + p2x, p1y + p2y, p1z + p2x) 
        if the units of p1 and p2 are the same return in the same unit.
        else return in mm
        '''
        if self.unit == other.unit:
            return Vector(self.x + other.x, self.y + other.y, self.z + other.z,
                         unit = self.unit, n = max(self.n,other.n))
        else:
            p1 = self.copy()
            p1.change_unit_to()
            p2 = other.copy()
            p2.change_unit_to()
            return Vector(p1.x + p2.x, p1.y + p2.y, p1.z + p2.z,n = max(p1.n,p2.n))


    def __neg__(self):
        return Vector(-self.x, -self.y, -self.z, unit = self.unit, n = self.n)


    def __sub__(self, other):
        '''
        p1 - p2 = (p1x - p2x, p1y - p2y, p1z - p2x) 
        if the units of p1 and p2 are the same return in the same unit.
        else return in mm
        '''
        if self.unit == other.unit:
            return Vector(self.x - other.x, self.y - other.y, self.z - other.z,
                         unit = self.unit, n = max(self.n,other.n))
        else:
            p1 = self.copy()
            p1.change_unit_to()
            p2 = other.copy()
            p2.change_unit_to()
            return Vector(p1.x - p2.x, p1.y - p2.y, p1.z - p2.z,n = max(p1.n,p2.n))


    def __mul__(self, other):
        '''
        dot mul 
        '''
        if isinstance(other,int) or isinstance(other,float):
            return Vector(self.x * other, self.y * other, self.z * other, unit = self.unit, n = self.n)
        elif isinstance(other,Vector):
            if self.unit != other.unit:
                v1 = self.copy()
                v1.change_unit_to()
                v2 = other.copy()
                v2.change_unit_to()
                return float(np.multiply(v1.mat,v2.mat).sum())
            else:
                return float(np.multiply(self.mat,other.mat).sum())
            
        else:
            raise TypeError("int or float or Vector expected")


    def __rmul__(self, other):
        '''
        dot mul 
        '''
        return Vector.__mul__(self,other)


    def __matmul__(self, other):
        if isinstance(other,Vector):
            if self.unit == other.unit:
                return Vector(self.y * other.z - self.z * other.y,
                              self.z * other.x - self.x * other.z,
                              self.x * other.y - self.y * other.x,
                              unit = self.unit, n = self.n)
            else:
                v1 = self.copy()
                v1.change_unit_to()
                v2 = other.copy()
                v2.change_unit_to()
                return Vector(v1.y * v2.z - v1.z * v2.y,
                              v1.z * v2.x - v1.x * v2.z,
                              v1.x * v2.y - v1.y * v2.x, n = self.n)   
        else:
            raise TypeError("Vector expected")
            

    def __truediv__(self, k):
        '''
        p1 / k = (p1x / k, p1y / k, p1z / k) 
        '''
        if isinstance(k,int) or isinstance(k,float):
            if k == 0:
                raise TypeError("can't divided by 0")
            else:
                return Vector(self.x / k, self.y / k, self.z / k, unit = self.unit, n = self.n)
        else:
            raise TypeError("int or float expected")
        
            
    def __eq__(self, other):
        # p1 == p2
        if self.unit == other.unit:
            if self.coords == other.coords: return True
            else: return False
        else:
            p = self.copy()
            p.change_unit_to(other.unit)
            if p.coords == other.coords: return True
            else: return False
            

                
#%% LineSegment
class LineSegment():
    def __init__(self, p1:Point, p2:Point, unit = None):
        if not isinstance(p1,Point) and not isinstance(p2,Point):
            raise TypeError("Point() expected")
        else:
            if p1.unit != p2.unit:
                if unit == None:
                    unit = 'mm'
                    logger.info("The units of p1 and p2 are different. The units are changed to mm.") 
                else :
                    logger.info(f"The units of p1 and p2 are different. The units are changed to {unit}.") 
                self.__p1 = p1.change_unit_to(unit)
                self.__p2 = p2.change_unit_to(unit)
            elif p1.unit != unit and unit != None:
                self.__p1 = p1.change_unit_to(unit)
                self.__p2 = p2.change_unit_to(unit) 
            else:
                self.__p1 = p1
                self.__p2 = p2
                unit = p1.unit
            self.__unit = unit
    
    @property
    def p1(self):
        return self.__p1

    @property
    def p2(self):
        return self.__p2

    @property
    def unit(self):
        return self.__unit   

    @property
    def coords(self):
        return [self.p1.coords,self.p2.coords] 

    @property
    def length(self):
        return self.vector.norm 

    @property
    def vector(self):
        return Vector(self.p2.x - self.p1.x , self.p2.y - self.p1.y, 
                      self.p2.z - self.p1.z, unit = self.unit,
                      n = max(self.p1.n,self.p2.n)) 
    
    @property
    def unitVector(self):
        v = self.vector
        v.normalised()
        return v
    
    def change_unit_to(self, tounit = 'mm'):
        self.__p1.change_unit_to(tounit)
        self.__p2.change_unit_to(tounit)
        self.__unit = tounit
    #todo
    def extend_by(self, dis, anchor:Point):  
        pass
    
    
    def extend_to(self, p:Point): 
        pass
 
    
    def move_by(self, vector): 
        self.__p1.move_by(vector)
        self.__p2.move_by(vector)

    
    def parallel_offset(self, dis, side = 'right'): 
        pass            
            
    
    def rotation(self, anchor:Point, angel): 
        pass             

    
    def distance(self, other):
        # return distance of point to given point ,line or polygon
        pass
 
    
    def intersection(self, other):
        # return intersection of line to given point ,line or polygon
        if isinstance(other, Point):
            if other.intersects(self):
                return other
            else:
                return []
        elif isinstance(other, LineSegment):
            pass
        else:pass


    def copy(self):
        return copy(self)
    
    
    def deepcopy(self):
        return deepcopy(self)
    

    def __dict__(self):
        sDict = {}
        sDict['p1'] = self.p1.__dict__()
        sDict['p2'] = self.p2.__dict__()
        sDict['unit'] = self.unit
        return sDict

#%% MultiLineSegment
class MultiLineSegment():
    def __init__(self, plist:list, unit = None):
        for p in plist:
            if not isinstance(p,Point):
                raise TypeError("Point() expected in input list")
        n = len(plist)
        if n < 3:
            raise TypeError(f"At least 3 points should be provided,only {n} points provided")
        else:
            if unit == None:
                unit = plist[0].unit
            for i in range(n - 1):
                if plist[i].unit != unit:
                    plist[i].change_unit_to(unit)
                if plist[i+1].unit != unit:
                    plist[i+1].change_unit_to(unit)
            self._points = plist
            self._unit = unit
            
    @property
    def lines(self):
        lines = []
        for i in range(len(self._points) - 1):
            lines.append(LineSegment(self._points[i] , self._points[i+1]))        
        return lines

    @property
    def unit(self):
        return self._unit   

    @property
    def points(self):
        return self._points 

    @property
    def length(self):
        '''sum of each line‘s length '''
        return sum([l.length for l in self.lines])
      

    def move_by(self, vector): 
        for p in self._points():
            p.move_by(vector)


    def copy(self):
        return copy(self)
    
    
    def deepcopy(self):
        return deepcopy(self)


    def __dict__(self):
        sDict = {}
        sDict['points'] = []
        for p in self._points:
            sDict['points'].append(p.__dict__())
        sDict['unit'] = self._unit
        return sDict
        

class MultiLineRing(MultiLineSegment):
    def __init__(self, plist:list, unit = None):
        super().__init__(plist, unit)
        if plist[0] != plist[-1]:
            self.points.append(plist[0])
                
          
#%% Polygon
class Polygon():
    def __init__(self, shell = None, holes = None, unit = None):
        if shell != None:
            if isinstance(shell,list):
                n = len(shell)
                if n < 3:
                    raise TypeError(f"At least 3 points should be provided,only {n} points provided")
                else: 
                    if shell[0] == shell[-1]:
                        shell.remove(shell[-1])
                    for p in shell:
                        if not isinstance(p,Point):
                            raise TypeError("Point() expected in input list")
                    self._shell = geo.clockwise(shell)
            elif isinstance(shell,MultiLineRing):
                self._shell = geo.clockwise(shell.points[:-1])
                
            else:
                raise TypeError("list of Point() or MultiLineRing() expected in shell")
        else:
            raise TypeError("At least 3 points should be provided as shell")
        if holes != None:    
            if isinstance(holes,MultiLineRing):
                self._holes = [geo.anticlockwise(holes.points)]
            elif isinstance(holes,list):
                hs = []
                for h in holes:
                    if isinstance(h,list):
                        n = len(h)
                        if n < 3:
                            raise TypeError(f"At least 3 points should be provided,only {n} points provided")  
                        else:
                            if h[0] == h[-1]:
                                h.remove(h[-1])
                            for hp in h:
                                if not isinstance(hp,Point):
                                    raise TypeError("Point() expected in input list")
                            hs.append(geo.anticlockwise(h))                       
                    elif isinstance(h,MultiLineRing):
                        hs.append(geo.anticlockwise(h.points[:-1]))
                self._holes = hs
        else:
            self._holes = []
        self._unit = shell[0].unit
        
        
    @property
    def shell(self):
        return self._shell

    @property
    def holes(self):
        return self._holes
    
    @property
    def unit(self):
        return self._unit   

    @property
    def area(self):
        area = geo.get_area(self.shell)
        if self.holes != None:
            for h in self.holes:
                area -= geo.get_area(h)
        return area
      
    @property
    def normVector(self):
        return Vector(self.shell[0],self.shell[1],unit = self.unit) @ Vector(self.shell[1],self.shell[2],unit = self.unit)

    
    def move_by(self, vector):
        for p in self._shell:
            p.move_by(vector)
        for hole in self._holes:
            for p in hole:
                p.move_by(vector)            
                
    
    def get_planeC(self):
        '''
        Returns
        -------
        np.mat
            [a,b,c,d]: nomalized parameters of a plane.
        '''
        v1 = Vector(self.shell[0],self.shell[1])
        for i in range(2,len(self.shell)):
            v2 = Vector(self.shell[0],self.shell[i],unit = self.unit)
            v = v1 @ v2
            d = v.norm
            if d != 0: break
        v.normalised()
        return np.mat([v.x, v.y, v.z, -(v.mat.T.dot(self.shell[0].mat)[0,0])])
        
        
    def copy(self):
        return copy(self)
    
    
    def deepcopy(self):
        return deepcopy(self)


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
        return sDict
        
        
#%% Cube
class Cube():
    def __init__(self, bottom = None, height = None, unit = None):
        if bottom != None:
            if isinstance(bottom,list):
                n = len(bottom)
                if n < 3:
                    raise TypeError(f"At least 3 points should be provided,only {n} points provided")
                else:                
                    for p in bottom:
                        if not isinstance(p,Point):
                            raise TypeError("Point() expected in input list")
                    self._bottom = geo.clockwise(bottom)
            elif isinstance(bottom,MultiLineRing):
                self._bottom = geo.clockwise(bottom.points)
                
            else:
                raise TypeError("list of Point() or MultiLineRing() expected in shell")
        else:
            raise TypeError("At least 3 points should be provided as shell")
        self._height = height
        self._unit = bottom[0].unit
         
    @property
    def bottom(self):
        return self._bottom

    @property
    def height(self):
        return self._height
    
    @property
    def unit(self):
        return self._unit   

    @property
    def area(self):
        return geo.get_area(self.bottom)
        
    @property
    def volume(self):
        return self.area*self.height
    
    @property
    def normVector(self):
        return Vector(self.bottom[0],self.bottom[1]) @ Vector(self.bottom[1],self.bottom[2])

    
    def move_by(self, vector):
        for p in self._bottom:
            p.move_by(vector)                   
        
        
    def copy(self):
        return copy(self)
    
    
    def deepcopy(self):
        return deepcopy(self)        


    def __dict__(self):
        sDict = {}
        sDict['bottom'] = []
        for p in self._bottom:
            sDict['bottom'].append(p.__dict__())
        sDict['height'] = self.height
        sDict['unit'] = self._unit
        return sDict    

        
        
        
    