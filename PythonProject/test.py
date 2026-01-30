f = open("C:/Users/CAOZH/Desktop/read.txt", "r",encoding="utf-8") # 打开文件
print(type(f))  # <class '_io.TextIOWrapper'> f为文件对象
for lines in open("C:/Users/CAOZH/Desktop/read.txt","r",encoding="utf-8"):
	print(lines)





# print(f.readline()) # 读一行内容 ，内容为字符串类型，包含换行符，如：\n
# print(f.readline()) # 读一行内容 ，内容为字符串类型，包含换行符，如：\n
# print(f.readline()) # 读一行内容 ，内容为字符串类型，包含换行符，如：\n







# print(f.read(10)) # 读10个字，内容为字符串类型，包含换行符，如：\n
# print(f.read()) # 读全部内容 ，内容为字符串类型，包含换行符，如：\n， 他是接着第一个read(10)读取到的位置开始读，而不是从头开始对



# l = f.readlines(); #读全部内容
# print(l)



# # r = f.read(10)    #
# # print(f"打印10个字{r}")   #读10个字
# # print(f.read())   #读全部
#
# l = f.readline()  # 读一行
# print(f"{l}")   #打印一行

