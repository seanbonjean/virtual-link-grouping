from collections import defaultdict
import xlrd


def get_candidate_node(groups: list[set], v_map: dict, node_num: int):
    # 将本extention工程中的数据格式转化为cluster那个工程的数据格式
    node_group = [list(group) for group in groups]
    channelrate_dict = v_map
    edge_nodes_count = len(node_num)
    file_path = "./30nodes.xls"
    sheet_index = 0
    workbook = xlrd.open_workbook(file_path)
    sheet = workbook.sheet_by_index(sheet_index)
    channel_connectivity = {}
    for r in range(sheet.nrows):
        for c in range(sheet.ncols):
            channel_connectivity[(r, c)] = sheet.cell_value(r, c)
# def get_candidate_node(node_group: list, edge_nodes: list, edge_nodes_count: int, channelrate_dict: dict, channel_connectivity: dict, mserv_receive_data_count: dict)
    # 先对每个节点按“连通权值”排序（连通权值定义为：自身节点到其他所有节点的通信速率之和）
    connected_weight_order_map = defaultdict(int)
    for i in range(edge_nodes_count):
        for j in range(edge_nodes_count):
            if i == j:
                continue
            connected_weight_order_map[i] += channelrate_dict[(i, j)]
    # sorted_makespan_map = dict(sorted(makespan_map.items(), key=lambda item: item[1])[:allocate_mserv_to_node_group_result[node_group_index]])
    connected_weight_order_map = dict(connected_weight_order_map)
    connected_weight_order_map = dict(
        sorted(connected_weight_order_map.items(), key=lambda item: item[1], reverse=True))
    print("connected_weight_order_map 连通权值及其降序排列结果 (format: [{节点序号: 连通权值}, ...]): ",
          connected_weight_order_map)
    # 然后，对每个节点群，先寻找与群内节点直连条数>=3的“无请求节点”
    hub_nodes = []
    for single_node_group in node_group:
        if len(single_node_group) < 3:  # 节点群内节点数小于3,该节点群不可能存在直连条数>=3的“无请求节点”，直接跳过
            continue
        for connected_node_index in range(edge_nodes_count):
            # 选出不在节点群中的节点
            if connected_node_index in single_node_group:
                continue
            connectivity_node_list = []
            for single_group_node in single_node_group:
                if channel_connectivity[(single_group_node, connected_node_index)] == 1:
                    connectivity_node_list.append(single_group_node)
            if len(connectivity_node_list) >= 3:
                # 计算这些“无请求节点”的一组Δa=放枢纽 – 放va（va的个数就是第1步时节点群内节点数，即有用户请求节点的节点数），计算Δa的顺序按va的“连通性”从小到大排序的顺序，只要计算到有某个Δa<0就把该无用户请求的节点放入这个节点群，如果遍历后全都>0就不放入
                # 公式左边 放枢纽 sigma 计算（似乎只需要计算一次就行）
                # hub_node_tran_time = sum([mserv_receive_data_count[mserv.num][other_node] / channelrate_dict[
                #     (connected_node_index, other_node)] for other_node in connectivity_node_list])
                # 改为计算全部节点群内的全部节点
                # 确认一下公式里的 ri
                hub_node_tran_time = sum([mserv_receive_data_count[mserv.num][other_node] / channelrate_dict[
                    (connected_node_index, other_node)] for other_node in single_node_group])
                # 连通节点排序，按连通节点权值排序
                connectivity_node_list = sorted(connectivity_node_list, key=lambda x: list(
                    connected_weight_order_map.keys()).index(x))
                for other_node in connectivity_node_list:
                    delta = hub_node_tran_time - sum([mserv_receive_data_count[mserv.num][group_node] /
                                                      channelrate_dict[(group_node, other_node)] for group_node in
                                                      connectivity_node_list if group_node != other_node])
                    if delta < 0:
                        single_node_group.append(connected_node_index)
                        hub_nodes.append(connected_node_index)
                        break
    print("hub node 枢纽节点列表: ", hub_nodes)  # 枢纽节点
    print("node group after add hub nodes (加入枢纽节点后的节点群列表，其中单个元素为组成对应节点群的节点的列表): ",
          node_group)
