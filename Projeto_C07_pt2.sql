-- =====================================================================
-- projeto final - bancos de dados - parte 2
-- tema: clinica medica
--
-- sumario
--   1. criacao do banco e das tabelas (ddl) + heranca
--   2. carga inicial de dados (minimo 5 registros por tabela)
--   3. comandos dml (insert, update, delete) e transacao
--   4. objetos programaveis: function, view, procedure e trigger
--   5. usuarios e role
--   6. consultas complexas com join (1:1, 1:n, n:m, heranca, recursivo)
--
-- implementacoes extras (detalhadas nos comentarios de cada trecho):
--   * indices para a agenda do medico e para a busca por nome
--   * transacao com rollback na secao de dml
--   * segunda function (fn_total_consultas_realizadas)
--   * segunda view (vw_pacientes_convenios)
--   * trigger de conflito tambem no update
--   * triggers que garantem a heranca disjunta (paciente ou medico)
--   * permissao por coluna na role (update so de data, horario e status)
--   * consultas adicionais: recursiva (supervisor) e com subconsulta
-- =====================================================================

SET NAMES utf8mb4;

-- =====================================================================
-- 1. ddl - banco e tabelas
-- =====================================================================
DROP DATABASE IF EXISTS clinica_medica;
CREATE DATABASE clinica_medica CHARACTER SET utf8mb4;
USE clinica_medica;

-- ---------------------------------------------------------------------
-- heranca (table-per-type)
--   pessoa   = superclasse (dados comuns)
--   paciente = subclasse (a pk tambem e fk para pessoa)
--   medico   = subclasse (a pk tambem e fk para pessoa)
-- cada subclasse guarda so os seus atributos especificos; os dados
-- comuns ficam em pessoa, evitando repetir nome, cpf, email e telefone.
-- ---------------------------------------------------------------------
CREATE TABLE Pessoa (
    idPessoa INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    cpf VARCHAR(14) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    telefone VARCHAR(20)
);

CREATE TABLE Paciente (
    Pessoa_idPessoa INT PRIMARY KEY,
    data_nascimento DATE NOT NULL,
    numero_sus VARCHAR(20),

    FOREIGN KEY (Pessoa_idPessoa)
        REFERENCES Pessoa(idPessoa)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- idsupervisor = relacionamento recursivo (um medico supervisiona outros).
-- pode ser null: o medico no topo da hierarquia nao tem supervisor.
CREATE TABLE Medico (
    Pessoa_idPessoa INT PRIMARY KEY,
    crm VARCHAR(20) NOT NULL UNIQUE,
    especialidade VARCHAR(45) NOT NULL,
    data_contratacao DATE NOT NULL,
    idSupervisor INT NULL,

    FOREIGN KEY (Pessoa_idPessoa)
        REFERENCES Pessoa(idPessoa)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    FOREIGN KEY (idSupervisor)
        REFERENCES Medico(Pessoa_idPessoa)
        ON DELETE SET NULL
        ON UPDATE CASCADE
);

-- relacionamento 1:1 com paciente: o unique na fk garante um unico
-- prontuario por paciente.
CREATE TABLE Prontuario (
    idProntuario INT AUTO_INCREMENT PRIMARY KEY,
    data_abertura DATE NOT NULL,
    observacoes TEXT,
    Paciente_Pessoa_idPessoa INT NOT NULL UNIQUE,

    FOREIGN KEY (Paciente_Pessoa_idPessoa)
        REFERENCES Paciente(Pessoa_idPessoa)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- relacionamentos 1:n com paciente e com medico (um paciente e um medico
-- podem ter varias consultas). o medico usa on delete restrict para nao
-- apagar o historico de consultas ao remover um medico.
CREATE TABLE Consulta (
    idConsulta INT AUTO_INCREMENT PRIMARY KEY,
    data_consulta DATE NOT NULL,
    horario TIME NOT NULL,
    status ENUM('agendada', 'realizada', 'cancelada') NOT NULL DEFAULT 'agendada',
    Paciente_Pessoa_idPessoa INT NOT NULL,
    Medico_Pessoa_idPessoa INT NOT NULL,

    FOREIGN KEY (Paciente_Pessoa_idPessoa)
        REFERENCES Paciente(Pessoa_idPessoa)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    FOREIGN KEY (Medico_Pessoa_idPessoa)
        REFERENCES Medico(Pessoa_idPessoa)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

CREATE TABLE Convenio (
    idConvenio INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    telefone VARCHAR(20)
);

-- relacionamento n:m entre paciente e convenio. a tabela intermediaria
-- tem nome proprio (adesaoconvenio) e atributos proprios (carteirinha e
-- data de adesao). a pk composta impede adesao duplicada.
CREATE TABLE AdesaoConvenio (
    Paciente_Pessoa_idPessoa INT,
    Convenio_idConvenio INT,
    numero_carteirinha VARCHAR(30) NOT NULL,
    data_adesao DATE NOT NULL,

    PRIMARY KEY (Paciente_Pessoa_idPessoa, Convenio_idConvenio),

    FOREIGN KEY (Paciente_Pessoa_idPessoa)
        REFERENCES Paciente(Pessoa_idPessoa)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    FOREIGN KEY (Convenio_idConvenio)
        REFERENCES Convenio(idConvenio)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- extra: indices para acelerar as buscas mais frequentes.
--  * agenda de um medico por data e horario (tambem usada pelo trigger
--    de conflito de horario, que consulta exatamente essas colunas)
--  * busca de pessoas pelo nome
CREATE INDEX idx_consulta_medico_data ON Consulta (Medico_Pessoa_idPessoa, data_consulta, horario);
CREATE INDEX idx_pessoa_nome ON Pessoa (nome);


-- =====================================================================
-- 2. carga inicial 
-- =====================================================================

-- heranca: primeiro a superclasse (pessoa), depois as subclasses,
-- reaproveitando o mesmo id.
-- pessoas 1 a 5 serao medicos; 6 a 11 serao pacientes.
INSERT INTO Pessoa (nome, cpf, email, telefone) VALUES
('Carlos Eduardo Almeida', '111.222.333-01', 'carlos.almeida@clinica.com', '(35) 99901-0001'),
('Fernanda Lima Barbosa',  '111.222.333-02', 'fernanda.lima@clinica.com',  '(35) 99901-0002'),
('Ricardo Souza Tavares',  '111.222.333-03', 'ricardo.souza@clinica.com',  '(35) 99901-0003'),
('Juliana Costa Ribeiro',  '111.222.333-04', 'juliana.costa@clinica.com',  '(35) 99901-0004'),
('Marcos Pereira Dias',    '111.222.333-05', 'marcos.pereira@clinica.com', '(35) 99901-0005'),
('Ana Beatriz Rocha',      '222.333.444-06', 'ana.rocha@email.com',        '(35) 98801-0006'),
('João Pedro Martins',     '222.333.444-07', 'joao.martins@email.com',     '(35) 98801-0007'),
('Mariana Ferreira Lopes', '222.333.444-08', 'mariana.lopes@email.com',    '(35) 98801-0008'),
('Lucas Gabriel Santos',   '222.333.444-09', 'lucas.santos@email.com',     NULL),
('Camila Oliveira Nunes',  '222.333.444-10', 'camila.nunes@email.com',     '(35) 98801-0010'),
('Rafael Nogueira Silva',  '222.333.444-11', 'rafael.silva@email.com',     '(35) 98801-0011');

-- o supervisor precisa existir antes de ser referenciado: o medico 1
-- (sem supervisor) entra primeiro.
INSERT INTO Medico (Pessoa_idPessoa, crm, especialidade, data_contratacao, idSupervisor) VALUES
(1, 'CRM-MG 10001', 'Cardiologia',   '2015-03-10', NULL),
(2, 'CRM-MG 10002', 'Pediatria',     '2017-08-21', 1),
(3, 'CRM-MG 10003', 'Ortopedia',     '2018-02-05', 1),
(4, 'CRM-MG 10004', 'Dermatologia',  '2020-06-15', 2),
(5, 'CRM-MG 10005', 'Clínica Geral', '2022-01-17', 2);

INSERT INTO Paciente (Pessoa_idPessoa, data_nascimento, numero_sus) VALUES
(6,  '1990-04-12', '700000000000001'),
(7,  '1985-11-30', '700000000000002'),
(8,  '2001-07-08', NULL),
(9,  '1978-01-25', '700000000000004'),
(10, '1995-09-17', '700000000000005'),
(11, '2010-12-02', '700000000000006');

INSERT INTO Prontuario (data_abertura, observacoes, Paciente_Pessoa_idPessoa) VALUES
('2024-02-10', 'Pressão arterial em acompanhamento.',        6),
('2024-03-05', 'Sem comorbidades registradas.',              7),
('2024-05-20', 'Alergia a dipirona.',                        8),
('2023-11-14', 'Histórico de lesão no joelho direito.',      9),
('2025-01-08', 'Acompanhamento dermatológico.',              10),
('2025-06-30', 'Paciente pediátrico; vacinação em dia.',     11);

INSERT INTO Consulta (data_consulta, horario, status, Paciente_Pessoa_idPessoa, Medico_Pessoa_idPessoa) VALUES
('2026-09-01', '08:00:00', 'realizada', 6,  1),
('2026-09-01', '09:00:00', 'realizada', 7,  5),
('2026-09-02', '10:30:00', 'realizada', 8,  4),
('2026-09-03', '14:00:00', 'cancelada', 9,  3),
('2026-09-08', '08:30:00', 'realizada', 9,  3),
('2026-09-10', '11:00:00', 'realizada', 11, 2),
('2026-10-05', '09:30:00', 'realizada', 6,  1),
('2026-10-20', '15:00:00', 'agendada',  10, 4),
('2026-11-04', '08:00:00', 'agendada',  7,  5),
('2026-11-10', '16:00:00', 'agendada',  8,  1);

INSERT INTO Convenio (nome, telefone) VALUES
('VidaPlus Saúde',        '0800 111 0001'),
('Santa Cruz Convênios',  '0800 111 0002'),
('Mais Saúde',            '0800 111 0003'),
('Nova Vida Seguros',     '0800 111 0004'),
('Bem Estar Planos',      '0800 111 0005');

-- a paciente 8 fica sem convenio e o convenio 3 sem pacientes, de
-- proposito, para as consultas com left join mais adiante.
INSERT INTO AdesaoConvenio (Paciente_Pessoa_idPessoa, Convenio_idConvenio, numero_carteirinha, data_adesao) VALUES
(6,  1, 'VP-0001-A', '2024-02-10'),
(6,  2, 'SC-7788-B', '2025-01-15'),
(7,  1, 'VP-0002-A', '2024-03-05'),
(9,  4, 'NV-3310-D', '2023-12-01'),
(10, 5, 'BE-9001-E', '2025-02-20'),
(11, 1, 'VP-0003-A', '2025-07-01');


-- =====================================================================
-- 3. comandos dml
-- =====================================================================

-- insert: registra um novo agendamento. e a forma de incluir informacao
-- nova no banco (aqui, uma consulta futura da paciente 6 com o medico 3).
INSERT INTO Consulta (data_consulta, horario, status, Paciente_Pessoa_idPessoa, Medico_Pessoa_idPessoa)
VALUES ('2026-11-12', '10:00:00', 'agendada', 6, 3);

-- update: corrige/atualiza dados existentes sem apagar o registro.
-- aqui, o paciente lucas informou seu telefone, que estava vazio (null).
UPDATE Pessoa
   SET telefone = '(35) 98801-0009'
 WHERE idPessoa = 9;

-- update: apos o atendimento, a consulta passa de 'agendada' para
-- 'realizada'. mudar o status em vez de apagar e recriar preserva o
-- historico.
UPDATE Consulta
   SET status = 'realizada'
 WHERE idConsulta = 8;

-- delete: remove registros que nao tem mais utilidade. a consulta 4 foi
-- cancelada e reagendada (consulta 5), entao o registro cancelado e
-- removido. o where e obrigatorio; sem ele, o comando apagaria todas as
-- consultas.
DELETE FROM Consulta
 WHERE idConsulta = 4;

-- extra: transacao. agrupa comandos para que sejam desfeitos juntos se
-- algo der errado. dentro da transacao a alteracao e visivel; com
-- rollback ela e descartada e o banco volta ao estado anterior.
START TRANSACTION;
    UPDATE Consulta SET status = 'cancelada' WHERE idConsulta = 10;
    SELECT idConsulta, status FROM Consulta WHERE idConsulta = 10;  -- mostra 'cancelada'
ROLLBACK;
SELECT idConsulta, status FROM Consulta WHERE idConsulta = 10;      -- voltou a 'agendada'


-- =====================================================================
-- 4. objetos programaveis
-- =====================================================================
DELIMITER $$

-- ---------------------------------------------------------------------
-- function fn_idade
-- por que: calcular a idade a partir da data de nascimento e necessario
-- em varias consultas. guardar a idade em uma coluna ficaria
-- desatualizado com o tempo; a function calcula sempre no momento da
-- chamada e evita repetir a formula em cada select.
-- ---------------------------------------------------------------------
CREATE FUNCTION fn_idade(p_data_nascimento DATE)
RETURNS INT
NOT DETERMINISTIC
NO SQL
BEGIN
    RETURN TIMESTAMPDIFF(YEAR, p_data_nascimento, CURDATE());
END$$

-- ---------------------------------------------------------------------
-- extra: function fn_total_consultas_realizadas
-- por que: devolve quantas consultas um medico ja realizou, para uso em
-- relatorios de produtividade sem repetir o count com filtro em cada
-- consulta.
-- ---------------------------------------------------------------------
CREATE FUNCTION fn_total_consultas_realizadas(p_id_medico INT)
RETURNS INT
NOT DETERMINISTIC
READS SQL DATA
BEGIN
    DECLARE v_total INT;

    SELECT COUNT(*)
      INTO v_total
      FROM Consulta
     WHERE Medico_Pessoa_idPessoa = p_id_medico
       AND status = 'realizada';

    RETURN v_total;
END$$

-- ---------------------------------------------------------------------
-- procedure sp_cadastrar_paciente
-- por que: cadastrar um paciente envolve 3 inserts encadeados
-- (pessoa -> paciente -> prontuario) por causa da heranca e do 1:1.
-- a procedure executa tudo numa transacao: ou grava os tres registros
-- ou nenhum, evitando uma "pessoa" sem "paciente" caso algo falhe.
-- o exit handler desfaz tudo (rollback) e repassa o erro (resignal).
-- ---------------------------------------------------------------------
CREATE PROCEDURE sp_cadastrar_paciente(
    IN p_nome VARCHAR(100),
    IN p_cpf VARCHAR(14),
    IN p_email VARCHAR(100),
    IN p_telefone VARCHAR(20),
    IN p_data_nascimento DATE,
    IN p_numero_sus VARCHAR(20)
)
BEGIN
    DECLARE v_id INT;

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

        INSERT INTO Pessoa (nome, cpf, email, telefone)
        VALUES (p_nome, p_cpf, p_email, p_telefone);

        SET v_id = LAST_INSERT_ID();

        INSERT INTO Paciente (Pessoa_idPessoa, data_nascimento, numero_sus)
        VALUES (v_id, p_data_nascimento, p_numero_sus);

        INSERT INTO Prontuario (data_abertura, observacoes, Paciente_Pessoa_idPessoa)
        VALUES (CURDATE(), NULL, v_id);

    COMMIT;

    SELECT v_id AS idPessoa_cadastrada;
END$$

-- ---------------------------------------------------------------------
-- procedure sp_agendar_consulta
-- por que: centraliza as regras de agendamento (paciente e medico
-- existem, data nao e passada) e devolve mensagens de erro claras.
-- o conflito de horario do medico fica no trigger, que vale tambem para
-- inserts feitos fora da procedure.
-- ---------------------------------------------------------------------
CREATE PROCEDURE sp_agendar_consulta(
    IN p_id_paciente INT,
    IN p_id_medico INT,
    IN p_data DATE,
    IN p_horario TIME
)
BEGIN
    IF NOT EXISTS (SELECT 1 FROM Paciente WHERE Pessoa_idPessoa = p_id_paciente) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Paciente não encontrado.';
    END IF;

    IF NOT EXISTS (SELECT 1 FROM Medico WHERE Pessoa_idPessoa = p_id_medico) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Médico não encontrado.';
    END IF;

    IF p_data < CURDATE() THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Não é possível agendar consulta em data passada.';
    END IF;

    INSERT INTO Consulta (data_consulta, horario, status, Paciente_Pessoa_idPessoa, Medico_Pessoa_idPessoa)
    VALUES (p_data, p_horario, 'agendada', p_id_paciente, p_id_medico);

    SELECT LAST_INSERT_ID() AS idConsulta_agendada;
END$$

-- ---------------------------------------------------------------------
-- triggers de conflito de horario (insert e update)
-- por que: um medico nao pode ter duas consultas no mesmo dia e horario.
-- colocar a regra no banco garante que ela vale para qualquer aplicacao
-- ou usuario que grave em consulta. consultas canceladas liberam o
-- horario.
-- o trigger de insert e o requisito minimo; o de update e extra, pois
-- cobre o caso de remarcar uma consulta para um horario ocupado (o
-- idconsulta <> new.idconsulta evita comparar a consulta com ela mesma).
-- ---------------------------------------------------------------------
CREATE TRIGGER trg_consulta_conflito_insert
BEFORE INSERT ON Consulta
FOR EACH ROW
BEGIN
    IF NEW.status <> 'cancelada' AND EXISTS (
        SELECT 1
          FROM Consulta
         WHERE Medico_Pessoa_idPessoa = NEW.Medico_Pessoa_idPessoa
           AND data_consulta = NEW.data_consulta
           AND horario = NEW.horario
           AND status <> 'cancelada'
    ) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Conflito: o médico já possui consulta neste dia e horário.';
    END IF;
END$$

CREATE TRIGGER trg_consulta_conflito_update
BEFORE UPDATE ON Consulta
FOR EACH ROW
BEGIN
    IF NEW.status <> 'cancelada' AND EXISTS (
        SELECT 1
          FROM Consulta
         WHERE idConsulta <> NEW.idConsulta
           AND Medico_Pessoa_idPessoa = NEW.Medico_Pessoa_idPessoa
           AND data_consulta = NEW.data_consulta
           AND horario = NEW.horario
           AND status <> 'cancelada'
    ) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Conflito: o médico já possui consulta neste dia e horário.';
    END IF;
END$$

-- ---------------------------------------------------------------------
-- extra: triggers da heranca disjunta
-- por que: no modelo, a especializacao de pessoa e disjunta (isa): uma
-- pessoa e paciente ou medico, nunca os dois. o banco nao impoe isso
-- sozinho, entao estes triggers impedem que a mesma pessoa entre nas
-- duas subclasses. se o grupo preferir permitir os dois papeis, basta
-- remover estes dois triggers.
-- ---------------------------------------------------------------------
CREATE TRIGGER trg_paciente_nao_e_medico
BEFORE INSERT ON Paciente
FOR EACH ROW
BEGIN
    IF EXISTS (SELECT 1 FROM Medico WHERE Pessoa_idPessoa = NEW.Pessoa_idPessoa) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Herança disjunta: esta pessoa já é médica e não pode ser paciente.';
    END IF;
END$$

CREATE TRIGGER trg_medico_nao_e_paciente
BEFORE INSERT ON Medico
FOR EACH ROW
BEGIN
    IF EXISTS (SELECT 1 FROM Paciente WHERE Pessoa_idPessoa = NEW.Pessoa_idPessoa) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Herança disjunta: esta pessoa já é paciente e não pode ser médica.';
    END IF;
END$$

DELIMITER ;

-- ---------------------------------------------------------------------
-- view vw_agenda_consultas
-- por que: a agenda exige juntar 5 tabelas (consulta, paciente, medico e
-- pessoa duas vezes). a view esconde esse join e entrega nomes legiveis,
-- sem expor cpf nem prontuario. fica facil de consultar e de liberar
-- para usuarios com acesso restrito (como a role da recepcao).
-- ---------------------------------------------------------------------
CREATE VIEW vw_agenda_consultas AS
SELECT c.idConsulta,
       c.data_consulta,
       c.horario,
       c.status,
       pp.nome AS paciente,
       pm.nome AS medico,
       m.especialidade
  FROM Consulta c
  JOIN Paciente pa ON pa.Pessoa_idPessoa = c.Paciente_Pessoa_idPessoa
  JOIN Pessoa   pp ON pp.idPessoa        = pa.Pessoa_idPessoa
  JOIN Medico   m  ON m.Pessoa_idPessoa  = c.Medico_Pessoa_idPessoa
  JOIN Pessoa   pm ON pm.idPessoa        = m.Pessoa_idPessoa;

-- extra: view vw_pacientes_convenios
-- por que: resolve o n:m (paciente x convenio via adesaoconvenio) e mostra
-- quem tem qual convenio, com carteirinha e data de adesao, sem precisar
-- repetir os joins.
CREATE VIEW vw_pacientes_convenios AS
SELECT p.idPessoa AS idPaciente,
       p.nome     AS paciente,
       cv.nome    AS convenio,
       ac.numero_carteirinha,
       ac.data_adesao
  FROM AdesaoConvenio ac
  JOIN Paciente pa ON pa.Pessoa_idPessoa = ac.Paciente_Pessoa_idPessoa
  JOIN Pessoa   p  ON p.idPessoa         = pa.Pessoa_idPessoa
  JOIN Convenio cv ON cv.idConvenio      = ac.Convenio_idConvenio;


-- ---------------------------------------------------------------------
-- testes dos objetos
-- ---------------------------------------------------------------------

-- function: idade de um paciente e produtividade dos medicos
SELECT fn_idade('1990-04-12') AS idade_exemplo;

SELECT p.nome AS medico,
       fn_total_consultas_realizadas(m.Pessoa_idPessoa) AS consultas_realizadas
  FROM Medico m
  JOIN Pessoa p ON p.idPessoa = m.Pessoa_idPessoa
 ORDER BY consultas_realizadas DESC;

-- procedure: cadastra a paciente 12 (pessoa + paciente + prontuario)
CALL sp_cadastrar_paciente('Beatriz Campos Moreira', '222.333.444-12',
                           'beatriz.moreira@email.com', '(35) 98801-0012',
                           '1999-03-22', NULL);

-- procedure: agenda uma consulta para daqui a 7 dias
CALL sp_agendar_consulta(6, 4, DATE_ADD(CURDATE(), INTERVAL 7 DAY), '10:00:00');

-- trigger de update (caso valido): remarca a consulta 9 para outro horario
UPDATE Consulta SET horario = '09:30:00' WHERE idConsulta = 9;

-- os testes abaixo geram erro de proposito (o trigger barra a operacao).
--
-- conflito de horario (o medico 5 ja atende em 2026-11-04 as 09:30):
-- INSERT INTO Consulta (data_consulta, horario, status, Paciente_Pessoa_idPessoa, Medico_Pessoa_idPessoa)
-- VALUES ('2026-11-04', '09:30:00', 'agendada', 10, 5);
--
-- heranca disjunta (o medico 1 nao pode virar paciente):
-- INSERT INTO Paciente (Pessoa_idPessoa, data_nascimento) VALUES (1, '1980-01-01');

-- views
SELECT * FROM vw_agenda_consultas
 WHERE status = 'agendada'
 ORDER BY data_consulta, horario;

SELECT * FROM vw_pacientes_convenios ORDER BY paciente, convenio;


-- =====================================================================
-- 5. usuarios e role
--
-- regras da role (principio do menor privilegio):
--   * pode consultar as tabelas e as views, exceto prontuario
--     (observacoes clinicas nao sao da alcada da recepcao);
--   * extra: pode alterar apenas data, horario e status da consulta
--     (permissao por coluna);
--   * cadastra pacientes e agenda consultas somente pelas procedures;
--   * nao pode delete nem alterar a estrutura.
-- =====================================================================
DROP USER IF EXISTS 'recepcao_ana'@'localhost';
DROP USER IF EXISTS 'recepcao_bruno'@'localhost';
DROP ROLE IF EXISTS 'role_recepcao';

CREATE ROLE 'role_recepcao';

GRANT SELECT ON clinica_medica.Pessoa                 TO 'role_recepcao';
GRANT SELECT ON clinica_medica.Paciente               TO 'role_recepcao';
GRANT SELECT ON clinica_medica.Medico                 TO 'role_recepcao';
GRANT SELECT ON clinica_medica.Consulta               TO 'role_recepcao';
GRANT SELECT ON clinica_medica.Convenio               TO 'role_recepcao';
GRANT SELECT ON clinica_medica.AdesaoConvenio         TO 'role_recepcao';
GRANT SELECT ON clinica_medica.vw_agenda_consultas    TO 'role_recepcao';
GRANT SELECT ON clinica_medica.vw_pacientes_convenios TO 'role_recepcao';
GRANT UPDATE (data_consulta, horario, status) ON clinica_medica.Consulta TO 'role_recepcao';
GRANT EXECUTE ON PROCEDURE clinica_medica.sp_cadastrar_paciente TO 'role_recepcao';
GRANT EXECUTE ON PROCEDURE clinica_medica.sp_agendar_consulta   TO 'role_recepcao';

CREATE USER 'recepcao_ana'@'localhost'   IDENTIFIED BY 'Ana@2026!';
CREATE USER 'recepcao_bruno'@'localhost' IDENTIFIED BY 'Bruno@2026!';

-- liga os dois usuarios a mesma role e a deixa ativa por padrao no login
GRANT 'role_recepcao' TO 'recepcao_ana'@'localhost', 'recepcao_bruno'@'localhost';
SET DEFAULT ROLE 'role_recepcao' TO 'recepcao_ana'@'localhost', 'recepcao_bruno'@'localhost';

-- conferencia: mostra o que cada usuario recebe por meio da role
SHOW GRANTS FOR 'recepcao_ana'@'localhost'   USING 'role_recepcao';
SHOW GRANTS FOR 'recepcao_bruno'@'localhost' USING 'role_recepcao';

-- teste manual: conecte em uma conexao nova como recepcao_ana e execute
SELECT * FROM vw_agenda_consultas;          -- funciona
-- SELECT * FROM Prontuario;                   -- erro 1142: acesso negado
-- DELETE FROM Consulta WHERE idConsulta = 1;  -- erro 1142: acesso negado


-- =====================================================================
-- 6. consultas complexas com join
-- =====================================================================

-- ---------------------------------------------------------------------
-- 6.1 relacionamento 1:1 (paciente x prontuario) + heranca (pessoa)
-- ficha dos pacientes com idade (function) e dados do prontuario.
-- ---------------------------------------------------------------------
SELECT p.idPessoa,
       p.nome,
       fn_idade(pa.data_nascimento) AS idade,
       pr.idProntuario,
       pr.data_abertura,
       pr.observacoes
  FROM Paciente pa
  JOIN Pessoa     p  ON p.idPessoa = pa.Pessoa_idPessoa
  JOIN Prontuario pr ON pr.Paciente_Pessoa_idPessoa = pa.Pessoa_idPessoa
 ORDER BY pr.data_abertura;

-- ---------------------------------------------------------------------
-- 6.2 relacionamento 1:n (medico x consulta)
-- resumo de consultas por medico. o left join mantem medicos sem consulta.
-- ---------------------------------------------------------------------
SELECT pm.nome AS medico,
       m.especialidade,
       COUNT(c.idConsulta)                              AS total_consultas,
       COUNT(CASE WHEN c.status = 'realizada' THEN 1 END) AS realizadas,
       COUNT(CASE WHEN c.status = 'agendada'  THEN 1 END) AS agendadas,
       COUNT(CASE WHEN c.status = 'cancelada' THEN 1 END) AS canceladas
  FROM Medico m
  JOIN Pessoa pm        ON pm.idPessoa = m.Pessoa_idPessoa
  LEFT JOIN Consulta c  ON c.Medico_Pessoa_idPessoa = m.Pessoa_idPessoa
 GROUP BY m.Pessoa_idPessoa, pm.nome, m.especialidade
 ORDER BY total_consultas DESC, pm.nome;

-- ---------------------------------------------------------------------
-- 6.3 relacionamento n:m (paciente x convenio via adesaoconvenio)
-- quantidade e nomes dos pacientes por convenio (inclui convenios vazios).
-- ---------------------------------------------------------------------
SELECT cv.nome AS convenio,
       COUNT(ac.Paciente_Pessoa_idPessoa) AS qtd_pacientes,
       GROUP_CONCAT(p.nome ORDER BY p.nome SEPARATOR ', ') AS pacientes
  FROM Convenio cv
  LEFT JOIN AdesaoConvenio ac ON ac.Convenio_idConvenio = cv.idConvenio
  LEFT JOIN Paciente pa       ON pa.Pessoa_idPessoa = ac.Paciente_Pessoa_idPessoa
  LEFT JOIN Pessoa p          ON p.idPessoa = pa.Pessoa_idPessoa
 GROUP BY cv.idConvenio, cv.nome
 ORDER BY qtd_pacientes DESC, cv.nome;

-- 6.3.1 pacientes sem convenio (left join + is null)
SELECT p.idPessoa, p.nome
  FROM Paciente pa
  JOIN Pessoa p                ON p.idPessoa = pa.Pessoa_idPessoa
  LEFT JOIN AdesaoConvenio ac  ON ac.Paciente_Pessoa_idPessoa = pa.Pessoa_idPessoa
 WHERE ac.Convenio_idConvenio IS NULL;

-- ---------------------------------------------------------------------
-- 6.4 os tres relacionamentos (1:1, 1:n e n:m) numa unica consulta
-- ficha completa do paciente. count(distinct) e group_concat(distinct)
-- evitam contar em dobro as linhas multiplicadas pelos joins.
-- ---------------------------------------------------------------------
SELECT p.nome                                   AS paciente,
       fn_idade(pa.data_nascimento)             AS idade,
       pr.data_abertura                         AS prontuario_aberto_em,   -- 1:1
       COUNT(DISTINCT c.idConsulta)             AS total_consultas,        -- 1:n
       GROUP_CONCAT(DISTINCT cv.nome ORDER BY cv.nome SEPARATOR ', ') AS convenios  -- n:m
  FROM Paciente pa
  JOIN Pessoa p                ON p.idPessoa = pa.Pessoa_idPessoa
  JOIN Prontuario pr           ON pr.Paciente_Pessoa_idPessoa = pa.Pessoa_idPessoa
  LEFT JOIN Consulta c         ON c.Paciente_Pessoa_idPessoa = pa.Pessoa_idPessoa
  LEFT JOIN AdesaoConvenio ac  ON ac.Paciente_Pessoa_idPessoa = pa.Pessoa_idPessoa
  LEFT JOIN Convenio cv        ON cv.idConvenio = ac.Convenio_idConvenio
 GROUP BY pa.Pessoa_idPessoa, p.nome, pa.data_nascimento, pr.data_abertura
 ORDER BY total_consultas DESC, p.nome;

-- ---------------------------------------------------------------------
-- 6.5 heranca: todas as pessoas com o seu papel (superclasse x subclasses)
-- ---------------------------------------------------------------------
SELECT p.idPessoa,
       p.nome,
       p.cpf,
       CASE WHEN pa.Pessoa_idPessoa IS NOT NULL THEN 'Paciente'
            WHEN m.Pessoa_idPessoa  IS NOT NULL THEN 'Médico'
            ELSE 'Sem papel definido'
       END AS papel
  FROM Pessoa p
  LEFT JOIN Paciente pa ON pa.Pessoa_idPessoa = p.idPessoa
  LEFT JOIN Medico   m  ON m.Pessoa_idPessoa  = p.idPessoa
 ORDER BY papel, p.nome;

-- ---------------------------------------------------------------------
-- 6.6 extra: relacionamento recursivo, medico e seu supervisor (auto-join)
-- a tabela medico aparece duas vezes: uma como o medico e outra como o
-- supervisor dele. o left join mantem quem nao tem supervisor.
-- ---------------------------------------------------------------------
SELECT pm.nome AS medico,
       m.especialidade,
       ps.nome AS supervisor
  FROM Medico m
  JOIN Pessoa pm        ON pm.idPessoa = m.Pessoa_idPessoa
  LEFT JOIN Medico sup  ON sup.Pessoa_idPessoa = m.idSupervisor
  LEFT JOIN Pessoa ps   ON ps.idPessoa = sup.Pessoa_idPessoa
 ORDER BY ps.nome, pm.nome;

-- ---------------------------------------------------------------------
-- 6.7 extra: join + subconsulta, medicos com mais consultas que a media
-- a subconsulta calcula a media de consultas por medico (total de
-- consultas dividido pelo numero de medicos com consulta).
-- ---------------------------------------------------------------------
SELECT pm.nome AS medico,
       m.especialidade,
       COUNT(c.idConsulta) AS total_consultas
  FROM Consulta c
  JOIN Medico m  ON m.Pessoa_idPessoa = c.Medico_Pessoa_idPessoa
  JOIN Pessoa pm ON pm.idPessoa = m.Pessoa_idPessoa
 GROUP BY m.Pessoa_idPessoa, pm.nome, m.especialidade
HAVING COUNT(c.idConsulta) > (
           SELECT COUNT(*) / COUNT(DISTINCT Medico_Pessoa_idPessoa)
             FROM Consulta
       )
 ORDER BY total_consultas DESC;