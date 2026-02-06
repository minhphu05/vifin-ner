from pymongo import MongoClient 

client = MongoClient ('mongodb://localhost:27017/')

database = client ["financial_news"]

cafeF = database ["bcm"]