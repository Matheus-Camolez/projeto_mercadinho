-- MySQL dump 10.13  Distrib 26.7.0, for macos26.6 (arm64)
--
-- Host: localhost    Database: mydb
-- ------------------------------------------------------
-- Server version	26.7.0

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;
SET @MYSQLDUMP_TEMP_LOG_BIN = @@SESSION.SQL_LOG_BIN;
SET @@SESSION.SQL_LOG_BIN= 0;

--
-- GTID state at the beginning of the backup 
--


--
-- Table structure for table `Categoria`
--

DROP TABLE IF EXISTS `Categoria`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Categoria` (
  `codigo_categoria` int NOT NULL AUTO_INCREMENT,
  `nome_categoria` varchar(100) NOT NULL,
  PRIMARY KEY (`codigo_categoria`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Categoria`
--

LOCK TABLES `Categoria` WRITE;
/*!40000 ALTER TABLE `Categoria` DISABLE KEYS */;
INSERT INTO `Categoria` VALUES (1,'Laticínios'),(2,'Bebidas'),(3,'Padaria'),(4,'Hortifruti'),(5,'Limpeza');
/*!40000 ALTER TABLE `Categoria` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Cliente`
--

DROP TABLE IF EXISTS `Cliente`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Cliente` (
  `codigo_cliente` int NOT NULL AUTO_INCREMENT,
  `nome` varchar(100) NOT NULL,
  `contato` varchar(50) NOT NULL,
  `ativo` tinyint(1) NOT NULL DEFAULT '1',
  PRIMARY KEY (`codigo_cliente`)
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Cliente`
--

LOCK TABLES `Cliente` WRITE;
/*!40000 ALTER TABLE `Cliente` DISABLE KEYS */;
INSERT INTO `Cliente` VALUES (1,'Maria Oliveira','(11) 98765-4321',1),(2,'João dos Santos','(11) 97654-3210',1),(3,'Ana Clara Souza editado','(11) 96543-2109',1),(4,'Carlos Eduardo','(11) 95432-1098',1),(5,'Fernanda Lima','(11) 94321-0987',1),(6,'Silmari','6799999999',0),(7,'Cliente Teste','(67)9 9999999',1);
/*!40000 ALTER TABLE `Cliente` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Divida`
--

DROP TABLE IF EXISTS `Divida`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Divida` (
  `cod_divida` int NOT NULL AUTO_INCREMENT,
  `cod_saida` int NOT NULL,
  `valor_divida` decimal(10,2) NOT NULL,
  `data_divida` date NOT NULL,
  `data_vencimento` date DEFAULT NULL,
  `situacao` varchar(30) NOT NULL,
  `ativo` tinyint(1) NOT NULL DEFAULT '1',
  PRIMARY KEY (`cod_divida`),
  UNIQUE KEY `cod_saida_UNIQUE` (`cod_saida`),
  CONSTRAINT `fk_divida_saida` FOREIGN KEY (`cod_saida`) REFERENCES `Saída` (`codigo_saida`)
) ENGINE=InnoDB AUTO_INCREMENT=14 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Divida`
--

LOCK TABLES `Divida` WRITE;
/*!40000 ALTER TABLE `Divida` DISABLE KEYS */;
INSERT INTO `Divida` VALUES (1,1,9.60,'2026-09-25','2026-10-25','Pendente',1),(2,2,8.50,'2026-09-26','2026-10-26','Pago',1),(3,3,6.90,'2026-09-27','2026-10-27','Pendente',1),(4,4,23.97,'2026-09-28','2026-10-28','Pendente',1),(5,5,10.00,'2026-09-29','2026-10-29','Pago',1),(13,6,50.00,'2026-11-23','2026-11-29','Pendente',0);
/*!40000 ALTER TABLE `Divida` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Entrada`
--

DROP TABLE IF EXISTS `Entrada`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Entrada` (
  `codigo_entrada` int NOT NULL,
  `data_entrada` date NOT NULL,
  `codigo_fornecedor` int NOT NULL,
  PRIMARY KEY (`codigo_entrada`),
  KEY `fk_cod_entrada_fornecedor_idx` (`codigo_fornecedor`),
  CONSTRAINT `fk_cod_entrada_fornecedor` FOREIGN KEY (`codigo_fornecedor`) REFERENCES `Fornecedor` (`codigo_fornec`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Entrada`
--

LOCK TABLES `Entrada` WRITE;
/*!40000 ALTER TABLE `Entrada` DISABLE KEYS */;
INSERT INTO `Entrada` VALUES (1,'2026-09-01',1),(2,'2026-09-05',2),(3,'2026-09-10',3),(4,'2026-09-15',4),(5,'2026-09-20',5),(6,'2026-11-29',1),(7,'2026-11-29',1);
/*!40000 ALTER TABLE `Entrada` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Fornecedor`
--

DROP TABLE IF EXISTS `Fornecedor`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Fornecedor` (
  `codigo_fornec` int NOT NULL AUTO_INCREMENT,
  `nome_fornecedor` varchar(300) NOT NULL,
  PRIMARY KEY (`codigo_fornec`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Fornecedor`
--

LOCK TABLES `Fornecedor` WRITE;
/*!40000 ALTER TABLE `Fornecedor` DISABLE KEYS */;
INSERT INTO `Fornecedor` VALUES (1,'Distribuidora Laticínios Silva'),(2,'Ambev Distribuição'),(3,'Panificadora Central LTDA'),(4,'HortiFruti do Vale'),(5,'Atacado de Limpeza Express');
/*!40000 ALTER TABLE `Fornecedor` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Item_Entrada`
--

DROP TABLE IF EXISTS `Item_Entrada`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Item_Entrada` (
  `quantd_recebida` decimal(10,3) NOT NULL,
  `preco_compra` decimal(5,2) NOT NULL,
  `cod_produto` int NOT NULL,
  `cod_entrada` int NOT NULL,
  PRIMARY KEY (`cod_entrada`,`cod_produto`),
  KEY `fk_itementrada_entrada_idx` (`cod_entrada`),
  KEY `fk_itementrada_produto` (`cod_produto`),
  CONSTRAINT `fk_itementrada_entrada` FOREIGN KEY (`cod_entrada`) REFERENCES `Entrada` (`codigo_entrada`),
  CONSTRAINT `fk_itementrada_produto` FOREIGN KEY (`cod_produto`) REFERENCES `Produto` (`codigo_produto`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Item_Entrada`
--

LOCK TABLES `Item_Entrada` WRITE;
/*!40000 ALTER TABLE `Item_Entrada` DISABLE KEYS */;
INSERT INTO `Item_Entrada` VALUES (50.000,3.20,1,1),(40.000,5.50,2,2),(20.000,4.00,3,3),(30.000,5.00,4,4),(60.000,1.50,5,5),(10.000,2.50,6,6),(5.000,2.50,6,7);
/*!40000 ALTER TABLE `Item_Entrada` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Item_Saída`
--

DROP TABLE IF EXISTS `Item_Saída`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Item_Saída` (
  `codigo_saida` int NOT NULL,
  `quantidade_saida` decimal(10,3) NOT NULL,
  `preco_saida` decimal(10,2) NOT NULL,
  `codigo_lote` int NOT NULL,
  PRIMARY KEY (`codigo_saida`,`codigo_lote`),
  KEY `fk_item_saida_lote_idx` (`codigo_lote`),
  CONSTRAINT `fk_item_saida_lote` FOREIGN KEY (`codigo_lote`) REFERENCES `Lote` (`codigo_lote`),
  CONSTRAINT `fk_itemsaida_saida` FOREIGN KEY (`codigo_saida`) REFERENCES `Saída` (`codigo_saida`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Item_Saída`
--

LOCK TABLES `Item_Saída` WRITE;
/*!40000 ALTER TABLE `Item_Saída` DISABLE KEYS */;
INSERT INTO `Item_Saída` VALUES (1,2.000,4.80,1),(1,2.000,5.70,2),(2,1.000,8.50,2),(3,1.000,6.90,3),(3,2.000,7.00,6),(4,3.000,7.99,4),(5,4.000,2.50,5),(6,8.000,3.50,6),(6,2.000,3.50,7),(7,2.000,4.50,7),(8,15.000,7.75,2);
/*!40000 ALTER TABLE `Item_Saída` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Lote`
--

DROP TABLE IF EXISTS `Lote`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Lote` (
  `numero_lote` varchar(50) NOT NULL,
  `data_validade` date DEFAULT NULL,
  `quantidade_lote` decimal(10,3) NOT NULL,
  `codigo_entrada` int NOT NULL,
  `codigo_produto` int NOT NULL,
  `codigo_lote` int NOT NULL AUTO_INCREMENT,
  PRIMARY KEY (`codigo_lote`),
  KEY `fk_lote_itementrada_idx` (`codigo_entrada`,`codigo_produto`),
  CONSTRAINT `fk_lote_itementrada` FOREIGN KEY (`codigo_entrada`, `codigo_produto`) REFERENCES `Item_Entrada` (`cod_entrada`, `cod_produto`)
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Lote`
--

LOCK TABLES `Lote` WRITE;
/*!40000 ALTER TABLE `Lote` DISABLE KEYS */;
INSERT INTO `Lote` VALUES ('LOT-2026-001','2026-10-15',50.000,1,1,1),('LOT-2026-002','2027-03-20',23.000,2,2,2),('LOT-2026-003','2026-10-05',20.000,3,3,3),('LOT-2026-004','2026-10-10',30.000,4,4,4),('LOT-2026-005','2028-01-01',60.000,5,5,5),('TESTE001','2026-11-30',0.000,6,6,6),('TESTE002','2026-12-30',1.000,7,6,7);
/*!40000 ALTER TABLE `Lote` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Pagamento`
--

DROP TABLE IF EXISTS `Pagamento`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Pagamento` (
  `cod_pagamento` int NOT NULL AUTO_INCREMENT,
  `cod_divida` int NOT NULL,
  `data_pagamento` date NOT NULL,
  `valor_pago` decimal(10,2) NOT NULL,
  `forma_pagamento` varchar(50) NOT NULL,
  `ativo` tinyint(1) NOT NULL DEFAULT '1',
  PRIMARY KEY (`cod_pagamento`),
  KEY `fk_pagamento_divida_idx` (`cod_divida`),
  CONSTRAINT `fk_pagamento_divida` FOREIGN KEY (`cod_divida`) REFERENCES `Divida` (`cod_divida`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Pagamento`
--

LOCK TABLES `Pagamento` WRITE;
/*!40000 ALTER TABLE `Pagamento` DISABLE KEYS */;
INSERT INTO `Pagamento` VALUES (1,2,'2026-09-27',8.50,'Dinheiro',1),(2,5,'2026-09-30',10.00,'Pix',1),(3,1,'2026-09-28',5.00,'Dinheiro',1),(4,3,'2026-09-29',2.00,'Pix',1),(5,4,'2026-09-30',10.00,'Cartão de Débito',1);
/*!40000 ALTER TABLE `Pagamento` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Produto`
--

DROP TABLE IF EXISTS `Produto`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Produto` (
  `codigo_barras` varchar(13) NOT NULL,
  `marca` varchar(300) NOT NULL,
  `peso_produto` varchar(4) NOT NULL,
  `estoque_minimo` decimal(2,0) NOT NULL,
  `nome_produto` varchar(300) NOT NULL,
  `codigo_produto` int NOT NULL AUTO_INCREMENT,
  `preco_venda` decimal(5,2) NOT NULL,
  `quantd_estoque` decimal(3,0) DEFAULT NULL,
  `codigo_categoria` int NOT NULL,
  `ativo` tinyint(1) NOT NULL DEFAULT '1',
  PRIMARY KEY (`codigo_produto`),
  KEY `fk_produto_categoria_idx` (`codigo_categoria`),
  CONSTRAINT `fk_produto_categoria` FOREIGN KEY (`codigo_categoria`) REFERENCES `Categoria` (`codigo_categoria`)
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Produto`
--

LOCK TABLES `Produto` WRITE;
/*!40000 ALTER TABLE `Produto` DISABLE KEYS */;
INSERT INTO `Produto` VALUES ('7891234567890','Laticínio Puro','1kg',10,'LEITE Integral 1L',1,4.80,50,1,1),('7891234567891','SuperCola','2kg',15,'Refrigerante Cola 2L',2,8.50,23,2,1),('7891234567892','PãoFresco','500g',5,'Pão de Forma 500g',3,6.90,20,3,1),('7891234567893','HortiValle','1kg',8,'Maçã Fuji (Kg)',4,7.99,30,4,1),('7891234567894','LimpoMais','500g',12,'Detergente Neutro 500ml',5,2.50,60,5,1),('7890000000001','Teste','200g',5,'Biscoito Teste',6,5.50,1,3,0),('11111111','Bauducco','200g',20,'Bolacha TESTE',7,4.70,NULL,3,0),('111111111','Bauducco','200g',20,'Biscoito TESTE',8,4.75,NULL,3,1),('111111111111','tio Lautério','5kg',30,'arroz',9,28.90,NULL,3,0);
/*!40000 ALTER TABLE `Produto` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Saída`
--

DROP TABLE IF EXISTS `Saída`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Saída` (
  `codigo_saida` int NOT NULL AUTO_INCREMENT,
  `data_saida` date NOT NULL,
  `codigo_cliente` int DEFAULT NULL,
  PRIMARY KEY (`codigo_saida`),
  KEY `fk_saida_cliente_idx` (`codigo_cliente`),
  CONSTRAINT `fk_saida_cliente` FOREIGN KEY (`codigo_cliente`) REFERENCES `Cliente` (`codigo_cliente`)
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Saída`
--

LOCK TABLES `Saída` WRITE;
/*!40000 ALTER TABLE `Saída` DISABLE KEYS */;
INSERT INTO `Saída` VALUES (1,'2026-09-25',1),(2,'2026-09-26',2),(3,'2026-09-27',3),(4,'2026-09-28',4),(5,'2026-09-29',5),(6,'2026-12-30',NULL),(7,'2026-12-30',NULL),(8,'2026-11-29',NULL);
/*!40000 ALTER TABLE `Saída` ENABLE KEYS */;
UNLOCK TABLES;
SET @@SESSION.SQL_LOG_BIN = @MYSQLDUMP_TEMP_LOG_BIN;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-11-30 16:47:05
