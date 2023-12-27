# -*- coding: utf-8 -*-
"""
Created on Fri Oct  1 09:37:55 2021

@author: JRY, gu jiefan
"""

"""
该文件仅供测试使用，并未写入接口文件
"""

from services.FromTo import from2XML
from services.DataStructure import *
from services.DataStructure.buildingDS import *
from services.Utils import geo_plot
import os
import re
import matplotlib.pyplot as plt
import logging


# 设置输出日志名称
logger = logging.getLogger("main.idf_editor")


# %% 获取防火分区polygon
def get_fire_polygon(bb):
    # TODO
    '''
    输入的bb里面有墙的属性是防火墙，根据这些防火墙返回不同防火墙的一个fireZoneDict
    fireZoneDict={防火分区编号（“防火分区{n}"）:区域边界的DataStructure.baseGeo.Polygon}
    '''
    import networkx as nx
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    def find_adjacentSpaceWithFunc(bb,target_spaceID):
        '''

        Parameters
        ----------
        bb : DataStructure
        target_spaceID : string

        Returns
        -------
        lis_adjacentSpace : list
            contains one or more than one spaceID

        '''
        
        lis_adjacentSpace = []
        # target_spaceID = 'F0::B0::G0::R1'
        for each_surface in bb.child('Surfaces').children.values():
            # 找到房间对应的墙
            if (each_surface.__dict__()['type'].split('_')[0] == 'Wall' and
                '::'.join(each_surface.__dict__()['ID'].split('::')[:4])==target_spaceID):
                # 不能是防火墙而且旁边要有房间
                # default: 'adjacentSpace'只有字符串和None两种属性
                if (each_surface.__dict__()['isFireWall'] == False and 
                    each_surface.__dict__()['adjacentSpace'] != None):
                    # 找这个墙对面的房间
                    for each_space in bb.child('Spaces').children.values():
                        # 这个房间不能是没功能的
                        if (each_space.ID == each_surface.__dict__()['adjacentSpace'] and
                            each_space.func != ''):
                            if each_space.ID not in lis_adjacentSpace:
                                lis_adjacentSpace.append(each_space.ID)
        
        return lis_adjacentSpace
    
    # 找每一个有功能的房间next to房间
    # 每个房间对面的房间不能是防火墙隔开的，而且不能是有没有功能房间
    dict_adjacentSpace = {}
    for each_space in bb.child('Spaces').children.values():
        if each_space.func != '':
            dict_adjacentSpace[each_space.ID] = find_adjacentSpaceWithFunc(bb,each_space.ID)
            
    # 把房间合并
    lis_allSpacesWithFunc = []
    for each_space in bb.child('Spaces').children.values():
        if each_space.func != '':
            lis_allSpacesWithFunc.append(each_space.ID)
    # 确认有功能的房间数量和连接关系的dict的长度是否一直
    assert len(lis_allSpacesWithFunc) == len(dict_adjacentSpace)
    
    # 生成连接关系的graph
    G = nx.Graph()
    for node, neighbors in dict_adjacentSpace.items():
        if neighbors == []:
            G.add_node(node)
        else:
            for neighbor in neighbors:
                G.add_edge(node, neighbor)
    
    # 根据防火分区把有功能的房间进行合并
    result = list(nx.connected_components(G))
    len_doublecheck = 0
    for set_FireZone in result:
        len_doublecheck += len(set_FireZone)
    
    # double check 参与合并的房间是所有的有功能的房间
    assert len_doublecheck == len(lis_allSpacesWithFunc)
    print('the number of Fire Zones is',len(result))
    
    fireZoneDict = {}
    k = 0
    for set_FireZone in result:
        lisPolygons = []
        for each_spaceID in set_FireZone:
            #print(each_spaceID)
            for each_surface in bb.child('Surfaces').children.values():
                if (each_surface.__dict__()['type'].split('_')[0] == 'Floor' and
                    '::'.join(each_surface.__dict__()['ID'].split('::')[:4])==each_spaceID):
                    lisPolygon_surface = []
                    for each_point in each_surface.shell:
                        lisPolygon_surface.append(each_point.coords)
                    lisPolygons.append(Polygon(lisPolygon_surface))
                    del lisPolygon_surface
        fireZoneDict['fireZone'+str(k)]=unary_union(lisPolygons)
        '''
        x,y = unary_union(lisPolygons).exterior.xy
        plt.plot(x,y)
        plt.show()
        '''
        del lisPolygons
        k = k + 1
    
    return fireZoneDict
#%%




def create_LoadDict(SizingPara):
    Outputpath = SizingPara.PathDict["LoadInputPath"]
    LoadDict = dict()
    print('start reading Json file')
    LoadDict["CoolingLoad"] = pj.input_json(
        'CoolingLoad', Outputpath).astype(float)  # unit:W
    LoadDict["HeatingLoad"] = pj.input_json(
        'HeatingLoad', Outputpath).astype(float)  # unit:W
    LoadDict["OACoolingLoad"] = pj.input_json(
        'OACoolingLoad', Outputpath).astype(float)  # unit:W
    LoadDict["OAHeatingLoad"] = pj.input_json(
        'OAHeatingLoad', Outputpath).astype(float)  # unit:W
    # @moon_ 之前出现过没有OALoad导致报错的情况，所以加了一个判断
    if (str(type(LoadDict["CoolingLoad"])) != "<class 'NoneType'>" and str(
            type(LoadDict["OACoolingLoad"])) != "<class 'NoneType'>"):
        LoadDict["ZoneCoolingLoad"] = LoadDict["CoolingLoad"] - \
                                      LoadDict["OACoolingLoad"]
    else:
        print("!ERROR: ESO中不存在CoolingLoad或OACoolingLoad")
    if (str(type(LoadDict["HeatingLoad"])) != "<class 'NoneType'>" and str(
            type(LoadDict["OAHeatingLoad"])) != "<class 'NoneType'>"):
        LoadDict["ZoneHeatingLoad"] = LoadDict["HeatingLoad"] - \
                                      LoadDict["OAHeatingLoad"]
    else:
        print("!ERROR: ESO中不存在HeatingLoad或OAHeatingLoad")
    LoadDict["LatentCoolingLoad"] = pj.input_json(
        'LatentCoolingLoad', Outputpath).astype(float)  # unit:W
    LoadDict["LatentHeatingLoad"] = pj.input_json(
        'LatentHeatingLoad', Outputpath).astype(float)  # unit:W
    LoadDict["OutdoorAirFlowRate"] = pj.input_json(
        'OutdoorAirFlowRate', Outputpath).astype(float)  # unit:m3/s
    LoadDict["WeatherData"] = pj.input_json(
        'WeatherData', Outputpath).astype(float)  # unit:m3/s
    SizingPara.LoadDict = LoadDict

    a = SizingPara.LoadDict
    b = a.get("CoolingLoad")
    c = b.columns
    c = list(c)
    b.sort_values(by=c, inplace=True, ascending=False)  # 降序排列
    d = b.iloc[5]  # 去除五天的最大值
    return SizingPara


def create_load_df(SizingPara):
    # df1、df2的大小是（8760，房间个数）
    df1 = SizingPara.LoadDict['CoolingLoad']
    df2 = SizingPara.LoadDict['OACoolingLoad']
    LoadList = []
    for c in df1.columns:
        room = dict()
        room['RoomName'] = c
        room['PeakCoolingLoad'] = df1[c].max()
        room['PeakOACoolingLoad'] = df2[c].max()
        # 室内冷负荷，用来计算室内总送风量
        room['IndoorCoolingLoad'] = df1[c].max() - df2[c].max()
        LoadList.append(room)
    # 准备数据
    load_df = pd.DataFrame(LoadList)
    RoomName = load_df['RoomName'].tolist()

    upper_RoomName = []
    for i in range(len(RoomName)):
        substrings = RoomName[i].split("::")[1].split("_")[3]
        upper_RoomName.append(substrings)
    load_df = load_df.assign(upper_RoomName=upper_RoomName)
    return load_df


def load_data_worksheet(InputName):
    if os.path.exists('./inputfiles/database/' + InputName):
        print("存在系统对照表信息")
        filename = './inputfiles/database/' + InputName + '/' + 'Check_system' + '.xlsx'
        Workbook_personnel = pd.read_excel(filename, sheet_name='人员用房', index_col=0).dropna(axis='columns')
        Workbook_highvoltage = pd.read_excel(filename, sheet_name='弱电用房', index_col=0).dropna(axis='columns')
        Workbook_lowvoltage = pd.read_excel(filename, sheet_name='强电用房', index_col=0).dropna(axis='columns')
        # Workbook_bigsystem = pd.read_excel(filename, sheet_name = '大系统',index_col = 0).dropna(axis='columns')

        Workbook_personnel['人员产湿量g/h'] = Workbook_personnel['人数'] * 0.115
        Workbook_highvoltage['人员产湿量g/h'] = Workbook_highvoltage['人数'] * 0.115
        Workbook_lowvoltage['人员产湿量g/h'] = Workbook_lowvoltage['人数'] * 0.115
        # Workbook_bigsystem['人员产湿量g/h'] = Workbook_bigsystem['人数'] * 0.115

        Workbook_personnel['英文对照'] = Workbook_personnel['英文对照'].str.upper()
        Workbook_highvoltage['英文对照'] = Workbook_highvoltage['英文对照'].str.upper()
        Workbook_lowvoltage['英文对照'] = Workbook_lowvoltage['英文对照'].str.upper()
        # Workbook_bigsystem['英文对照'] = Workbook_bigsystem['英文对照'].str.upper()
    else:
        print("缺少系统对照表信息")

    merged_df = pd.concat([Workbook_personnel, Workbook_highvoltage, Workbook_lowvoltage])  # , Workbook_bigsystem
    return merged_df


def system_load1(load_df, merged_df):
    # 合并两个 DataFrame
    merged_load_df = pd.merge(load_df, merged_df, left_on='upper_RoomName', right_on='英文对照', how='right')
    merged_load_df.drop(['upper_RoomName', '房间名称', '人数'], axis=1, inplace=True)
    new_df = merged_load_df.dropna()

    contrast_list = []
    RoomName = merged_df['英文对照'].tolist()
    system_name = merged_df.index.tolist()
    contrast_list.append(RoomName)
    contrast_list.append(system_name)

    RoomName_ = new_df['英文对照'].tolist()
    system_type = []
    for i in range(len(RoomName_)):
        for j in range(len(contrast_list[0])):
            if RoomName_[i] == contrast_list[0][j]:
                system_type.append(contrast_list[1][j])
    # 将列表附加在dataframe后面
    new_df['系统类型'] = system_type
    grouped_df = new_df.groupby('系统类型').agg({'人员产湿量g/h': 'sum', 'IndoorCoolingLoad': 'sum'})
    grouped_df['e'] = 3600 * grouped_df['IndoorCoolingLoad'] / 1000 / grouped_df['人员产湿量g/h']
    system_temp = [{'系统类型': '人员小系统', '设计温度': merged_df.loc['人员小系统', '室内设计温度'].tolist()[0]},
                   {'系统类型': '弱电小系统', '设计温度': merged_df.loc['弱电小系统', '室内设计温度'].tolist()[0]},
                   {'系统类型': '强电小房间', '设计温度': merged_df.loc['强电小房间', '室内设计温度'].tolist()[0]}]
    system_temp_df = pd.DataFrame(system_temp)
    grouped_df = pd.merge(system_temp_df, grouped_df, on='系统类型')
    return grouped_df


def calculate_h1(grouped_df):
    h_list1 = []
    for i in range(len(grouped_df.index.tolist())):
        # print(i)
        if grouped_df.index.tolist()[i] != '大系统':
            # print(grouped_df.index.tolist()[i])
            yici_ = yici1.psychart_plot1(N=grouped_df['设计温度'].tolist()[i], W=35.91, WRH=0.55,
                                         e=grouped_df['e'].tolist()[i], mixtureRate=0.1, deltS=10, p=101325,
                                         ptype='once',
                                         season='cooling', LRH=0.9, NRH=None, deltO=None,
                                         deltN=1)  # NRH可已知/未知 ，其余需设值，注意热湿比和送风温差同时过大会使送风点相对湿度超出范围
            h_result = dict()
            for j in yici_:
                if '_x' in j:
                    air_tuple = psychrolib.CalcPsychrometricsFromRelHum(yici_[j], yici_[j[:-1] + 'rh'] * 0.01, 101325)
                    print(j[:-1] + 'h: ' "%.3f" % (air_tuple[4] / 1000) + ' KJ/kg')
                    h_result['系统类型'] = grouped_df['系统类型'].tolist()[i]
                    h_result[j[:-1] + 'h'] = air_tuple[4] / 1000
            h_list1.append(h_result)
    return h_list1


def calculate_volumn2(InputName):
    if os.path.exists('./inputfiles/database/' + InputName):
        print("存在系统对照表信息")
        filename = './inputfiles/database/' + InputName + '/' + 'Check_system' + '.xlsx'
        Workbook_bigsystem = pd.read_excel(filename, sheet_name='大系统', index_col=0).dropna(axis='columns')

        Workbook_bigsystem['人员产湿量g/h'] = Workbook_bigsystem['人数'] * 0.115

        Workbook_bigsystem['英文对照'] = Workbook_bigsystem['英文对照'].str.upper()
    else:
        print("缺少系统对照表信息")
    return Workbook_bigsystem


def system_load2(load_df, Workbook_bigsystem):
    # 合并两个 DataFrame
    merged_load_df = pd.merge(load_df, Workbook_bigsystem, left_on='upper_RoomName', right_on='英文对照', how='right')
    merged_load_df.drop(['upper_RoomName', '房间名称', '人数'], axis=1, inplace=True)
    new_df = merged_load_df.dropna()

    contrast_list = []
    RoomName = Workbook_bigsystem['英文对照'].tolist()
    system_name = Workbook_bigsystem.index.tolist()
    contrast_list.append(RoomName)
    contrast_list.append(system_name)

    RoomName_ = new_df['英文对照'].tolist()
    system_type = []
    for i in range(len(RoomName_)):
        for j in range(len(contrast_list[0])):
            if RoomName_[i] == contrast_list[0][j]:
                system_type.append(contrast_list[1][j])
    # 将列表附加在dataframe后面
    new_df['系统类型'] = system_type
    grouped_df = new_df.groupby('系统类型').agg({'人员产湿量g/h': 'sum', 'IndoorCoolingLoad': 'sum'})
    grouped_df['e'] = 3600 * grouped_df['IndoorCoolingLoad'] / 1000 / grouped_df['人员产湿量g/h']
    system_temp = [
        {'系统类型': '站台大系统', '设计温度': Workbook_bigsystem.loc['站台大系统', '室内设计温度'].tolist()},
        {'系统类型': '站厅大系统', '设计温度': Workbook_bigsystem.loc['站厅大系统', '室内设计温度'].tolist()[0]}]
    system_temp_df = pd.DataFrame(system_temp)
    grouped_df = pd.merge(system_temp_df, grouped_df, on='系统类型')
    return grouped_df


def calculate_h2(grouped_df):
    h_list2 = []

    yici_ = yici2.psychart_plot3(N1=grouped_df.loc[0, '设计温度'], N2=grouped_df.loc[1, '设计温度'], W=35.91, WRH=0.55,
                                 e1=grouped_df.loc[0, 'e'], e2=grouped_df.loc[1, 'e'], mixtureRate=0.1, deltS=10,
                                 p=101325,
                                 ptype='once', season='cooling', LRH=0.9, NRH1=None, NRH2=None, deltO=1, deltN=1.5)
    h_result = dict()
    for j in yici_:
        if '_x' in j:
            air_tuple = psychrolib.CalcPsychrometricsFromRelHum(yici_[j], yici_[j[:-1] + 'rh'] * 0.01, 101325)
            print(j[:-1] + 'h: ' "%.3f" % (air_tuple[4] / 1000) + ' KJ/kg')
            h_result['系统类型'] = '大系统'
            h_result[j[:-1] + 'h'] = air_tuple[4] / 1000
    h_list2.append(h_result)
    return h_list2


def calculate_volumn(load_df, merged_df, h_list1, h_list2, grouped_df1, grouped_df2, Workbook_bigsystem):
    h1_temp_df = pd.DataFrame(h_list1)
    small_system_df = pd.merge(grouped_df1, h1_temp_df, on='系统类型')
    small_system_df['air_output'] = (small_system_df['IndoorCoolingLoad'] / 1000 / (
            small_system_df['interior_h'] - small_system_df['outlet_h'])) * 3600 / 1.29

    h2_temp_df = pd.DataFrame(h_list2)
    for i in range(len(grouped_df2['系统类型'].tolist())):
        if '站台大系统' in grouped_df2['系统类型'].tolist()[i]:
            grouped_df2.at[i, 'air_output'] = (grouped_df2['IndoorCoolingLoad'][i] / 1000 / (
                    h2_temp_df['interior_h'][0] - h2_temp_df['outlet_h'][0])) * 3600 / 1.29
            # grouped_df2['air_output'][i] = (grouped_df2['IndoorCoolingLoad'][i]/1000/(h2_temp_df['interior_h'][0]-h2_temp_df['outlet_h'][0]))*3600/1.29
        else:
            grouped_df2.at[i, 'air_output'] = (grouped_df2['IndoorCoolingLoad'][i] / 1000 / (
                    h2_temp_df['interior_h'][0] - h2_temp_df['outlet_h'][0])) * 3600 / 1.29
            # grouped_df2['air_output'][i] = (grouped_df2['IndoorCoolingLoad'][i]/1000/(h2_temp_df['interior2_h'][0]-h2_temp_df['outlet_h'][0]))*3600/1.29
    big_system_df = grouped_df2

    # 合并两个DataFrame
    combined_df = pd.concat([big_system_df, small_system_df])
    # 删除包含空值的列
    combined_df = combined_df.dropna(axis=1)
    ###将索引后移
    merged_df = merged_df.reset_index()

    # Workbook_bigsystem1 = Workbook_bigsystem.reset_index()
    # merged_df1 = pd.concat([Workbook_bigsystem1, merged_df])

    # for j in range(len(load_df['upper_RoomName'].tolist())):
    #     for i in range(len(merged_df['英文对照'].tolist())):
    #         if merged_df1['英文对照'].tolist()[i] == load_df['upper_RoomName'].tolist()[j]:
    #             load_df['upper_RoomName'][j] = merged_df1['系统类型'].tolist()[i]
    #         else:
    #             load_df['upper_RoomName'][j] =0
    # 将负荷计算表添加系统类型的列
    small_load_df = pd.merge(load_df, merged_df[['英文对照', '系统类型']], left_on='upper_RoomName',
                             right_on='英文对照')
    Workbook_bigsystem = Workbook_bigsystem.reset_index()
    big_load_df = pd.merge(load_df, Workbook_bigsystem[['英文对照', '系统类型']], left_on='upper_RoomName',
                           right_on='英文对照')

    # 重命名
    combined_df.rename(columns={'air_output': 'total_air_output'}, inplace=True)
    combined_df.rename(columns={'IndoorCoolingLoad': 'total_CoolingLoad'}, inplace=True)

    small_merged_df = pd.merge(small_load_df, combined_df, on='系统类型')
    small_merged_df['indoorair_output'] = (small_merged_df['IndoorCoolingLoad'] / small_merged_df[
        'total_CoolingLoad']) * small_merged_df['total_air_output']
    small_merged_df['10%_total_air_output'] = small_merged_df['indoorair_output'] / 10

    big_merged_df = pd.merge(big_load_df, combined_df, on='系统类型')
    big_merged_df['indoorair_output'] = (big_merged_df['IndoorCoolingLoad'] / big_merged_df['total_CoolingLoad']) * \
                                        big_merged_df['total_air_output']
    big_merged_df['10%_total_air_output'] = big_merged_df['indoorair_output'] / 10

    small_merged_df = pd.merge(small_merged_df, merged_df[['英文对照', '人数']], left_on='upper_RoomName',
                               right_on='英文对照')
    small_merged_df['30per_fresh_air'] = small_merged_df['人数'] * 30
    small_merged_df['final_fresh_air'] = small_merged_df[['30per_fresh_air', '10%_total_air_output']].max()
    output_small_xlsx = small_merged_df.to_excel('output_small.xlsx', index=False)

    big_merged_df = pd.merge(big_merged_df, Workbook_bigsystem[['英文对照', '人数']], left_on='upper_RoomName',
                             right_on='英文对照')
    big_merged_df['12.6per_fresh_air'] = big_merged_df['人数'] * 12.6
    big_merged_df['final_fresh_air'] = big_merged_df[['12.6per_fresh_air', '10%_total_air_output']].max()
    output_big_xlsx = big_merged_df.to_excel('output_big.xlsx', index=False)

    return output_small_xlsx, output_big_xlsx


# %% 测函数
if __name__ == '__main__':

    XmlPath = r'E:\Windows_C\Desktop\GuProject\toCarry\xiade0731.xml'
    # 获取输入文件
    bb = from2XML.from_gbxml(XmlPath)
    # 绘图(可以直观看到已经有的防火边界线)
    geo_plot.draw_floorplan_from_bembody(bb,'F1',fireWall = True,ob = False,label = False)
    geo_plot.draw_floorplan_from_bembody(bb,'F0',fireWall = True,ob = False,label = False)
    # TODO
    fireZoneDict = get_fire_polygon(bb)
    
    # 检索房间功能
    funLst = []
    for each in bb.child('Spaces').children.values():
        funLst.append(each.func)
        #房间功能是''的都不考虑
    # 查看墙的信息
    for each in bb.child('Surfaces').children.values():
        if isinstance(each, ExteriorWall):
            break
    # 查看墙的所有信息
    each.__dict__()
    
    # 墙的id
    each.ID
    
    # 防火墙
    each.isFireWall == True
    
    # 墙的所属房间的id
    each.space
    # 墙相邻房间的id
    each.adjacentSpace
    
    # 在数据结构里获取指定id的元素（不需要管print出来的信息，只要a！=None就是找到了）
    a = bb.search_id(each.adjacentSpace)
    ########################################################################
    
    XmlPath = r'E:\Windows_C\Desktop\GuProject\toCarry\xiade0731.xml'
    # 获取输入文件
    bb = from2XML.from_gbxml(XmlPath)
    
    fireZoneDict = get_fire_polygon(bb)
    
    def find_adjacentSpaceWithFunc(bb,target_spaceID):
        '''

        Parameters
        ----------
        bb : DataStructure
        target_spaceID : string

        Returns
        -------
        lis_adjacentSpace : list
            contains one or more than one spaceID

        '''
        
        lis_adjacentSpace = []
        # target_spaceID = 'F0::B0::G0::R1'
        for each_surface in bb.child('Surfaces').children.values():
            # 找到房间对应的墙
            if (each_surface.__dict__()['type'].split('_')[0] == 'Wall' and
                '::'.join(each_surface.__dict__()['ID'].split('::')[:4])==target_spaceID):
                # 不能是防火墙而且旁边要有房间
                # default: 'adjacentSpace'只有字符串和None两种属性
                if (each_surface.__dict__()['isFireWall'] == False and 
                    each_surface.__dict__()['adjacentSpace'] != None):
                    # 找这个墙对面的房间
                    for each_space in bb.child('Spaces').children.values():
                        # 这个房间不能是没功能的
                        if (each_space.ID == each_surface.__dict__()['adjacentSpace'] and
                            each_space.func != ''):
                            if each_space.ID not in lis_adjacentSpace:
                                lis_adjacentSpace.append(each_space.ID)
        
        return lis_adjacentSpace
    
    # 找每一个有功能的房间next to房间
    # 每个房间对面的房间不能是防火墙隔开的，而且不能是有没有功能房间
    dict_adjacentSpace = {}
    for each_space in bb.child('Spaces').children.values():
        if each_space.func != '':
            dict_adjacentSpace[each_space.ID] = find_adjacentSpaceWithFunc(bb,each_space.ID)
            
    # 把房间合并
    lis_allSpacesWithFunc = []
    for each_space in bb.child('Spaces').children.values():
        if each_space.func != '':
            lis_allSpacesWithFunc.append(each_space.ID)
    # 确认有功能的房间数量和连接关系的dict的长度是否一直
    assert len(lis_allSpacesWithFunc) == len(dict_adjacentSpace)
    
    # 生成连接关系的graph
    G = nx.Graph()
    for node, neighbors in dict_adjacentSpace.items():
        if neighbors == []:
            G.add_node(node)
        else:
            for neighbor in neighbors:
                G.add_edge(node, neighbor)
    
    # 根据防火分区把有功能的房间进行合并
    result = list(nx.connected_components(G))
    len_doublecheck = 0
    for set_FireZone in result:
        len_doublecheck += len(set_FireZone)
    
    # double check 参与合并的房间是所有的有功能的房间
    assert len_doublecheck == len(lis_allSpacesWithFunc)
    print('the number of Fire Zones is',len(result))
    
    fireZoneDict = {}
    k = 0
    for set_FireZone in result:
        lisPolygons = []
        for each_spaceID in set_FireZone:
            #print(each_spaceID)
            for each_surface in bb.child('Surfaces').children.values():
                if (each_surface.__dict__()['type'].split('_')[0] == 'Floor' and
                    '::'.join(each_surface.__dict__()['ID'].split('::')[:4])==each_spaceID):
                    lisPolygon_surface = []
                    for each_point in each_surface.shell:
                        lisPolygon_surface.append(each_point.coords)
                    lisPolygons.append(Polygon(lisPolygon_surface))
                    del lisPolygon_surface
        fireZoneDict['fireZone'+str(k)]=unary_union(lisPolygons)
        '''
        x,y = unary_union(lisPolygons).exterior.xy
        plt.plot(x,y)
        plt.show()
        '''
        del lisPolygons
        k = k + 1
            
        
    
                
                
                
    
            
            
    
                
            
    
    
    
    
    
    
    
    
    
    
    
    
    
    # what is type in Surfaces
    typelis_Surfaces = []
    for each in bb.child('Surfaces').children.values():
        if each.__dict__()['type'] not in typelis_Surfaces:
            typelis_Surfaces.append(each.__dict__()['type'])
            
    # All Types about Surfaces: 
    # 'Wall_InteriorWall',
    # 'Wall_SlabOnGradeFloor',
    # 'Wall_ExteriorWall',
    # 'Floor_SlabOnGradeFloor',
    # 'Floor_InteriorFloor',
    # 'Floor_RaisedFloor'
    
    # how many floors in this one
    typelis_Floors = []
    for each in bb.child('Surfaces').children.values():
        if each.__dict__()['ID'].split('::')[0] not in typelis_Floors:
            typelis_Floors.append(each.__dict__()['ID'].split('::')[0])
            
    WallExlis_Floor = [] # WallEx: ExteriorWall
    # extract 外墙 regardless of FireWall
    for each_floor in typelis_Floors:
        WallEx_samefloor = [] # all the walls must be on the same floor
        for each in bb.child('Surfaces').children.values():
            if (each.__dict__()['ID'].split('::')[0] == each_floor and
                each.__dict__()['type'] == 'Wall_ExteriorWall'):
                WallEx_samefloor.append(each)
        WallExlis_Floor.append(WallEx_samefloor)
        del WallEx_samefloor
          
    WallFireInlis_Floor = [] # WallFireIn: Fire Wall exclude Exterior
    # extract InteriorWall but should be FireWall
    for each_floor in typelis_Floors:
        WallFireInlis_samefloor = []
        for each in bb.child('Surfaces').children.values():
            if (each.__dict__()['ID'].split('::')[0] == each_floor and
                each.__dict__()['type'] in ['Wall_InteriorWall', 'Wall_SlabOnGradeFloor'] and
                each.isFireWall == True):
                WallFireInlis_samefloor.append(each)
        WallFireInlis_Floor.append(WallFireInlis_samefloor)
        del WallFireInlis_samefloor    
               
    WallInNoFuncNoFire_Floor = [] # WallInNoFuncNoFire: Interior Wall but no Fire no Func 
    # extract InteriorWall but 不是防火墙 但是是没功能房间的墙
    for each_floor in typelis_Floors:
        WallInNoFuncNoFire_samefloor = []
        for each in bb.child('Surfaces').children.values():
            if (each.__dict__()['ID'].split('::')[0] == each_floor and
                each.__dict__()['type'] in ['Wall_InteriorWall', 'Wall_SlabOnGradeFloor'] and
                each.isFireWall == False):
                split_text = each.__dict__()['ID'].split('::')
                SpaceID1 = '::'.join(split_text[:4])
                SpaceID2 = each.__dict__()['adjacentSpace']
                for each_space in bb.child('Spaces').children.values():
                    if each_space.ID == SpaceID1:
                        Spacefunc1 = each_space.func
                        break
                for each_space in bb.child('Spaces').children.values():
                    if each_space.ID == SpaceID2:
                        Spacefunc2 = each_space.func
                        break
                if Spacefunc1 == '' and Spacefunc2 == '':
                    WallInNoFuncNoFire_samefloor.append(each)
                del SpaceID1,SpaceID2,Spacefunc1,Spacefunc2,split_text
        WallInNoFuncNoFire_Floor.append(WallInNoFuncNoFire_samefloor)
        del WallInNoFuncNoFire_samefloor
        
    # 把满足条件的内墙合并
    WallInEligible_Floor = []
    for i in range(len(typelis_Floors)):
        WallInEligible_samefloor = []
        for each in WallFireInlis_Floor[i]+WallInNoFuncNoFire_Floor[i]:
            if each not in WallInEligible_samefloor:
                WallInEligible_samefloor.append(each)
        WallInEligible_Floor.append(WallInEligible_samefloor)
        del WallInEligible_samefloor
            
    # 符合条件的内墙把坐标提出来
    WallIncoords_Floor = [] # corresponding to WallFireIn
    for each_sublis in WallInEligible_Floor:
        WallIncoords_samefloor = [] # only save 2D coordinates
        for each_wall in each_sublis:
            temp_lis = []
            for each_point in each_wall.shell:
                if (each_point.x,each_point.y) not in temp_lis:
                    temp_lis.append((each_point.x,each_point.y))
            WallIncoords_samefloor.append(set(temp_lis))
            del temp_lis
        WallIncoords_Floor.append(WallIncoords_samefloor)
        del WallIncoords_samefloor
        
    # 把符合条件的内墙的坐标index
    WallInindex_Floor = []
    for each_sublis in WallIncoords_Floor:
        WallInindex_samefloor = []
        WallIncoords_samefloor = []
        for i_wall in range(len(each_sublis)):
            if each_sublis[i_wall] not in WallIncoords_samefloor:
                WallIncoords_samefloor.append(each_sublis[i_wall])
                WallInindex_samefloor.append(i_wall)
        WallInindex_Floor.append(WallInindex_samefloor)
        del WallInindex_samefloor
        del WallIncoords_samefloor
        
    WallInFinal_Floor = [] # 把符合条件的墙再筛选一遍
    for i_floor in range(len(WallInEligible_Floor)):
        WallInFinal_Floor.append([WallInEligible_Floor[i_floor][i_eligible] 
                                  for i_eligible in WallInindex_Floor[i_floor]])
        
    plt.figure(figsize=(10,5))
    for i_floor in range(len(WallInFinal_Floor)):
        ax = plt.subplot(1,2,i_floor+1)
        for each_wall in WallInFinal_Floor[i_floor]:
            temp_lis = []
            for each_point in each_wall.shell:
                if [each_point.x,each_point.y] not in temp_lis:
                    temp_lis.append([each_point.x,each_point.y])
            ax.plot(np.array(temp_lis)[:,0],
                    np.array(temp_lis)[:,1],c='b')
            del temp_lis
        for each_wall in WallExlis_Floor[i_floor]:
            temp_lis = []
            for each_point in each_wall.shell:
                if [each_point.x,each_point.y] not in temp_lis:
                    temp_lis.append([each_point.x,each_point.y])
            ax.plot(np.array(temp_lis)[:,0],
                    np.array(temp_lis)[:,1],c='r')
            del temp_lis
            
        
        
        
    
    
    
    
    
    
        
        
        
    
    
    for each in bb.child('Surfaces').children.values():
        if re.match(r'(.*?)_',each.__dict__()['type']).group(1) == 'Wall':
            print(each.__dict__()['ID'])
            
            
    for each in bb.child('Spaces').children.values():
        print(each.func)
        
        
       
       
       
        
    
    
        
    
    
    
    
    
    
