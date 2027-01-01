#!/usr/bin/env python

import datetime
import time
import random
import os
import atexit
import io
import random
import types
import argparse
import logging
import pathlib
import base64
import pickle
import gzip
import urllib
import logging
import pprint



import yaml
import dotenv
import pyvirtualdisplay
import bs4
# import pyperclip
import pandas

# Selenium Manager é necessário para baixar automaticamente o driver para
# Firefox. No caso de Chromium, ele não é necessário porque o Fedora já
# disponibiliza o pacote chromedriver, sempre compatível com o Chromium da
# distribuição. Só que o Chromium apresentou problemas e parei de usá-lo.
os.environ["SE_MANAGER_PATH"] = "/usr/bin/selenium-manager"

import selenium
import selenium.webdriver
import selenium.webdriver.support.expected_conditions
import selenium.webdriver.support.ui


debug = False
driver = None
display = None


def get_browser_firefox(headless=False):
    global driver

    wsize=(1280,1280)

    # Firefox apresentou problemas no login e não tem certas funções que usamos
    # para extrair PDF e HTTP com referer. Não use Firefox para esta aplicação.
    options = selenium.webdriver.firefox.options.Options()

    # Esta instrumentação de geolocalização não funciona
    options.set_preference("geo.enabled", True)
    options.set_preference("geo.provider.use_corelocation", True)
    options.set_preference("geo.prompt.testing", True)
    options.set_preference("geo.prompt.testing.allow", True)
    # options.set_preference("geo.wifi.uri", 'data:application/json , { "status": "OK", "accuracy ": 100.0, "location": { "lat": 18.975080, "lng": 72.825838, "latitude": 18.975080, "longitude": 72.825838, "accuracy": 100.0 } }')

    if headless:
        options.add_argument("--headless")
        options.add_argument(f"--window-size={wsize[0]},{wsize[1]}")
        # options.add_argument(f"--screen-info={{0,0 {wsize[0]}x{wsize[1]}}}")

    driver = selenium.webdriver.Firefox(options=options)

    return driver



def get_browser_chrome(headless=False):
    global driver,dispaly,debug

    wsize=(1920,1280)

    # --- Configure Chromium ---
    if debug:
        service = selenium.webdriver.chrome.service.Service(
            service_args=["--verbose"],
            log_output="/tmp/chromedriver.log"
        )
    else:
        service = selenium.webdriver.chrome.service.Service()

    options = selenium.webdriver.chrome.options.Options()

    # More modern communication between Selenium and Chrome
    options.add_argument("--remote-debugging-pipe")

    # Better support into containers and not giving up on security because
    # Chrome doesn't run as root
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    if headless == 'xvfb':
        logging.debug("Criando um display X11 virtual frame buffer para Chromium para simular ambiente headless...")
        display = pyvirtualdisplay.Display(visible=True, size=wsize, backend="xvfb")
        display.start()
        options.add_argument("--start-fullscreen")
        options.add_argument(f"--display=:{display.display}")
    else:
        options.add_argument(f"--window-size={wsize[0]},{wsize[1]}")

    if headless == True:
        logging.debug("Chromium headless (que não funciona com ADP)...")
        options.add_argument("--headless=new")

    driver = selenium.webdriver.Chrome(options=options, service=service)

    atexit.register(kill_browser)

    return driver



def kill_browser():
    global driver

    if driver is not None:
        driver.quit()

    if display is not None:
        display.stop()



def adp_url():
    return os.getenv('ADP_URL','https://expert.hcm.adp.com/adpweb')



def adp_login(driver,usuario,senha):
    logging.debug("ADP login...")
    # Open the website
    driver.get(adp_url())

    # Quanto tempo esperar pelos elementos desejados da página.
    # Se os botões e campos desejados não aparecerem nesse período de tempo,
    # os métodos find_element() a seguir vão falhar e gerar uma excessão.
    driver.implicitly_wait(10)
    # time.sleep(10)

    # Preenche os campos de usuáro e senha para se logar
    username = (
        driver
        .find_element(
            selenium.webdriver.common.by.By.CSS_SELECTOR,
            "#login-form_username"
        )
        .shadow_root
        .find_element(
            selenium.webdriver.common.by.By.CSS_SELECTOR,
            "input"
        )
    )

    username.click()
    driver.execute_cdp_cmd(
        "Input.insertText",
        {"text": usuario}
    )

    username.send_keys(selenium.webdriver.common.keys.Keys.ENTER)

    driver.implicitly_wait(3)

    if debug:
        driver.save_screenshot("selenium-user.png")

    password = (
        driver
        .find_element(
            selenium.webdriver.common.by.By.CSS_SELECTOR,
            "#login-form_password"
        )
        .shadow_root
        .find_element(
            selenium.webdriver.common.by.By.CSS_SELECTOR,
            "input"
        )
    )

    # password.click()
    # driver.execute_cdp_cmd(
    #     "Input.insertText",
    #     {"text": senha}
    # )



    # (
    #     selenium.webdriver.common.action_chains
    #     .ActionChains(driver) \
    #     .click(password) \
    #     .send_keys(senha) \
    #     .perform()
    # )

    # (
    #     selenium.webdriver.common.action_chains
    #     .ActionChains(driver) \
    #     .click(password) \
    #     .send_keys(selenium.webdriver.common.keys.Keys.ENTER) \
    #     .perform()
    # )

    for c in senha:
        password.send_keys(c)
        time.sleep(0.05)
    # password.click()
    # password.send_keys(selenium.webdriver.common.keys.Keys.CONTROL, 'a')
    # password.send_keys(senha)
    # time.sleep(1)

    time.sleep(0.2)

    # Opção 1: Press ENTER to login
    password.send_keys(selenium.webdriver.common.keys.Keys.ENTER)

    # Opção 1.1: Press ENTER to login (outra forma)
    # selenium.webdriver.common.action_chains.ActionChains(driver).send_keys(selenium.webdriver.common.keys.Keys.ENTER).perform()

    # Opção 2: 3 tabs para posicinar foco no botão Entrar
    # selenium.webdriver.common.action_chains.ActionChains(driver).send_keys(selenium.webdriver.common.keys.Keys.TAB).perform()
    # selenium.webdriver.common.action_chains.ActionChains(driver).send_keys(selenium.webdriver.common.keys.Keys.TAB).perform()
    # selenium.webdriver.common.action_chains.ActionChains(driver).send_keys(selenium.webdriver.common.keys.Keys.TAB).perform()
    # selenium.webdriver.common.action_chains.ActionChains(driver).send_keys(selenium.webdriver.common.keys.Keys.ENTER).perform()

    # Opção 3: Click no botão "Entrar"
    # submit=(
    #     driver
    #     .find_element(
    #         selenium.webdriver.common.by.By.CSS_SELECTOR,
    #         "sdf-button#signBtn"
    #     )
    # )
    # selenium.webdriver.common.action_chains.ActionChains(driver).move_to_element(submit).click().perform()

    if debug:
        driver.save_screenshot("selenium-password.png")



def adp_go_demonstrativos(driver):
    logging.debug("Listando demonstrativos...")

    # Espera o frame correto ficar disponível
    (
        selenium.webdriver.support.ui.WebDriverWait(driver, 15).until(
            selenium.webdriver.support
            .expected_conditions
            .frame_to_be_available_and_switch_to_it(
                (selenium.webdriver.common.by.By.CSS_SELECTOR,"frame")
            )
        )
    )

    if debug:
        driver.save_screenshot("selenium-demonstrativos.png")

    # Acha o link que leva aos demonstrativos
    demonstrativos=(
        driver
        .find_element(
            selenium.webdriver.common.by.By.CSS_SELECTOR,
            "sfc-shell#shell"
        )
        .find_element(
            selenium.webdriver.common.by.By.CSS_SELECTOR,
            "waypoint-home"
        )
        .shadow_root
        .find_element(
            selenium.webdriver.common.by.By.CSS_SELECTOR,
            "sdf-box.lg-w-full"
        )
        .find_element(
            selenium.webdriver.common.by.By.CSS_SELECTOR,
            "waypoint-expert-box#waypoint-cmp"
        )
        .shadow_root
        .find_element(
            selenium.webdriver.common.by.By.CSS_SELECTOR,
            "sdf-link"
        )
        .shadow_root
        .find_element(
            selenium.webdriver.common.by.By.CSS_SELECTOR,
            "a"
        )
        .get_attribute("href")
    )

    # Click and wait for new page to be loaded before returning
    # demonstrativos.click()
    header_referer = dict(headers=dict(Referer=adp_url()))
    for demonstrativo in demonstrativos:
        # ADP se protege e exige requisição HTTP com referer, então mandamos o referer
        driver.execute_cdp_cmd("Network.enable", {})
        driver.execute_cdp_cmd("Network.setExtraHTTPHeaders", header_referer)
        driver.get(demonstrativos)



def adp_hash_demonstrativo(demonstrativo):
    """
    Calcula um simples hash único para 1 demonstrativo baseado em sua
    data de pagamento e código ADP.
    """
    return f"{demonstrativo.pagamento:%Y-%m-%d}:{demonstrativo.codigo}"



def adp_iterate_demonstrativos(driver,start_year,demonstrativos=None):
    logging.debug("Iterando demonstrativos...")

    if demonstrativos is None:
        demonstrativos=dict()

    driver.switch_to.default_content()

    try:
        # Espera o frame correto estar disponível e entra nele
        (
            selenium.webdriver.support.ui.WebDriverWait(driver, 15)
            .until(
                selenium.webdriver.support
                .expected_conditions
                .frame_to_be_available_and_switch_to_it(
                    (selenium.webdriver.common.by.By.CSS_SELECTOR,"frame")
                )
            )
        )

        if debug:
            driver.save_screenshot("selenium-demonstrativos-iter.png")

        # Continua a saga até o frame correto
        container=(
            driver
            .find_element(
                selenium.webdriver.common.by.By.CSS_SELECTOR,
                "sfc-shell#shell"
            )
            .find_element(
                selenium.webdriver.common.by.By.CSS_SELECTOR,
                "waypoint-bmprog"
            )
            .shadow_root
            .find_element(
                selenium.webdriver.common.by.By.CSS_SELECTOR,
                "iframe#BMPROG"
            )
        )

        (
            selenium.webdriver.support.ui.WebDriverWait(driver, 15).until(
                selenium.webdriver.support
                .expected_conditions
                .frame_to_be_available_and_switch_to_it(container)
            )
        )
    except:
        pass

    tab_navigator = driver.current_window_handle

    current = datetime.date.today()

    # Manipula os seletores de ano e mês para extrair metadados dos demonstrativos
    for year in range(current.year, start_year - 1, -1):
        # Seta o ano
        selenium.webdriver.support.ui.Select(
            driver
            .find_element(
                selenium.webdriver.common.by.By.CSS_SELECTOR,
                "select#vt_ano"
            )
        ).select_by_value(str(year))

        for month in range(current.month if current.year == year else 12, 0, -1):
            # Seta o mês
            selenium.webdriver.support.ui.Select(
                driver
                .find_element(
                    selenium.webdriver.common.by.By.CSS_SELECTOR,
                    "select#vt_mes"
                )
            ).select_by_value(f"{month:02d}")

            driver.implicitly_wait(2)

            # Pega as linhas certas da tabela
            rows = driver.find_elements(selenium.webdriver.common.by.By.CSS_SELECTOR, "table:nth-of-type(3) tr")

            if not len(rows)>=3:
                continue

            # Só continua se há demonstrativos nesse mês
            for i in range(3,len(rows)+1):
                cols = driver.find_elements(
                    selenium.webdriver.common.by.By.CSS_SELECTOR,
                    f"table:nth-of-type(3) tr:nth-of-type({i}) td"
                )

                if len(cols)!=4:
                    continue

                # Só continua se há o número certo de colunas
                # Coleta URL e metadados de todos os demonstrativos do mês
                # selecionado e guarda na lista de demonstrativos.
                demonstrativo = types.SimpleNamespace(
                    url          = urllib.parse.urljoin(
                        driver.current_url,
                        (
                            cols[0].find_element(
                                selenium.webdriver.common.by.By.CSS_SELECTOR,
                                "a"
                            ).get_attribute("href")
                        )
                    ),
                    codigo       = int(cols[0].text.strip()),
                    tipo         = cols[1].text.strip(),
                    competencia  = [
                        datetime.datetime.strptime(t, '%d/%m/%Y').date()
                        for t in cols[2].text.strip().split(' a ')
                    ],
                    pagamento    = datetime.datetime.strptime(cols[3].text.strip(), '%d/%m/%Y').date(),
                )

                h=adp_hash_demonstrativo(demonstrativo)

                if h not in demonstrativos:
                    demonstrativos[h]=demonstrativo
                    logging.info(
                        "Encontrado novo contracheque pago em %s (%s)",
                        demonstrativos[h].pagamento,
                        demonstrativos[h].tipo
                    )
                else:
                    logging.info(
                        "Contracheque pago em %s (%s) já registrado",
                        demonstrativos[h].pagamento,
                        demonstrativos[h].tipo
                    )



    # Com os metadados de cada demonstrativo disponíveis, vamos extrair cada
    # demonstrativo em sí, acessando sua URL específica
    header_referer = dict(headers=dict(Referer=adp_url()))
    for _,demonstrativo in demonstrativos.items():
        if hasattr(demonstrativo,'pdf') and hasattr(demonstrativo,'tables'):
            # Este demonstrativo já está completo
            continue

        # ADP se protege e exige requisição HTTP com referer, então mandamos o referer
        driver.execute_cdp_cmd("Network.enable", {})
        driver.execute_cdp_cmd("Network.setExtraHTTPHeaders", header_referer)
        driver.get(demonstrativo.url)

        driver.implicitly_wait(2)

        # Apaga um objeto visual interativo de sumarização, inútil para nossos PDFs
        try:
            driver.execute_script(
                "arguments[0].remove();",
                (
                    driver
                    .find_element(
                        selenium.webdriver.common.by.By.CSS_SELECTOR,
                        "div.total-layer"
                    )
                )
            )
        except selenium.common.exceptions.NoSuchElementException:
            pass

        logging.debug("Extrai dados do demonstrativo pago em %s", demonstrativo.pagamento)

        # Extrai versão PDF da página
        demonstrativo.pdf = base64.b64decode(
            driver.execute_cdp_cmd(
                "Page.printToPDF",
                dict(
                    printBackground = False,
                    landscape = False,
                )
            )['data']
        )

        # Encontra as tabelas
        demonstrativo.tables = (
            driver
            .find_element(
                selenium.webdriver.common.by.By.TAG_NAME,
                "form"
            )
            .find_elements(
                selenium.webdriver.common.by.By.XPATH,
                "./table"
            )
        )

        # Converte objetos Selenium das tabelas encontradas em objetos
        # BeautifulSoup, e assim nos desprendemos do browser.
        demonstrativo.tables = [
            bs4.BeautifulSoup(t.get_attribute("outerHTML"), "html.parser")
            for t in demonstrativo.tables
        ]

        # As tabelas extraidas:
        # {
        #     0: 'inutil',
        #     1: 'dados da empresa',
        #     2: 'dados do funcionário',
        #     3: 'banco e sumário',
        #     4: 'vazio',
        #     5: {
        #         2: 'dados',
        #         4: 'dados outros'
        #     },
        #     6: 'sumarização',
        #     7: 'vazio',
        #     8: 'vazio',
        #     9: 'vazio'
        # }

    # Não precisamos mais do browser
    driver.quit()

    # Retorna uma lista de dicts de demonstrativos extraidos
    # dict(url, codigo, tipo, competencia, pagamento, pdf, tables)
    return demonstrativos



def contabil(demonstrativos):
    """
    Converte para formato contábil as tabelas BeautifulSoup extraídas de ADP.
    Cada dict da lista demonstrativos passará a conter a chave `contabil` com um
    pandas.DataFrame muito útil.
    """
    for _,d in demonstrativos.items():
        if not len(d.tables)>5:
            continue

        d.contabil = (
            # Importa tabela principal e já marca-a com seu tipo
            pandas.read_html(
                io=io.StringIO(str(d.tables[5].find_all('table')[2])),
                decimal=',',
                thousands='.'
            )[0]
            .assign(
                demonstrativo=d.tipo,
            )

            # Concatena com sub-tabela "OUTROS"
            .pipe(
                lambda table: (
                    pandas.concat(
                        [
                            table,
                            pandas.read_html(
                                io=io.StringIO(str(d.tables[5].find_all('table')[4])),
                                decimal=',',
                                thousands='.'
                            )[0]
                            .assign(
                                demonstrativo=d.tipo + " (outros)",
                            )
                        ]
                    )
                    .reset_index(drop=True)
                    if len(d.tables[5].find_all('table')[4].find_all('tr'))>0
                    else table
                )
            )

            # Elimina colunas puramente visuais, com '|'
            .drop(columns=[1,3,5,7])

            # Dá nome oficial às colunas
            .rename(
                columns={
                    0: 'conta',
                    2: 'quantidade',
                    4: 'entrada',
                    6: 'saida'
                }
            )

            .assign(
                # Adiciona colunas de categorização do informe
                cod=d.codigo,
                competencia_ini=d.competencia[0],
                competencia_fim=d.competencia[1],
                pagamento=d.pagamento,
                demonstrativo=lambda table: table.demonstrativo.astype('category'),
                conta=lambda table: table.conta.astype('category'),

                # Converte valores em dados contábeis
                valor=lambda table: table.entrada.combine_first(table.saida * -1)
            )

            # Retorna somente colunas relevantes e na ordem certa
            ["pagamento competencia_ini competencia_fim cod demonstrativo conta quantidade valor".split()]
        )

    return demonstrativos



def contabilidade_total(demonstrativos):
    """
    Concatena todas as tabelas contábeis de todos os demonstrativo.
    """
    # Tabela cotábil completa
    return (
        pandas.concat(
            [
                d.contabil
                for _,d in demonstrativos.items()
                if hasattr(d,'contabil')
            ]
        )
        .reset_index(drop=True)

        .astype(
            {
                col: 'category'
                for col in "conta demonstrativo".split()
            }
        )

        .pipe(
            lambda table:
                table.astype(dict(categoria='category'))
                if 'categoria' in table.columns
                else table
        )

        # Ordena cronologicamente > demonstrativo > categoria
        .pipe(
            lambda table:
                table.sort_values('pagamento demonstrativo categoria'.split())
                if 'categoria' in table.columns
                else table.sort_values('pagamento demonstrativo'.split())

        )

        .reset_index(drop=True)

        # ['pagamento competencia_ini competencia_fim cod demonstrativo categoria conta quantidade valor'.split()]
    )



def mascaramento(demonstrativos,contas_nao_mascaraveis):
    """
    Multiplica tudo por um valor randômico qualquer (menos contas
    onde proporcional==False) para que eu possa apresentar a solução
    sem revelar valores reais do meu salário.
    """
    mascara = random.uniform(4, 31)

    for _,d in demonstrativos.items():
        if hasattr(d,'contabil'):
            d.contabil.update(
                d.contabil
                .query("conta not in @contas_nao_mascaraveis")
                .assign(
                    valor=lambda table: table.valor * mascara
                )
            )
    
    return demonstrativos



def calcula_sinteticas(demonstrativos, sinteticas):
    """
    Calcula contas sintéticas, que são contas virtuais que não existem no
    demonstrativo, mas que são úteis para contabilidade.
    """

    for _,d in demonstrativos.items():
        if hasattr(d,'contabil'):
            contas_sinteticas = [
                (
                    d.contabil
                    [d.contabil.conta.isin(detalhes['origem'])]
                    .assign(
                        # O nome da conta sintética
                        conta=cat,

                        # Conversão de valores usando o multiplicador da conta sintética
                        valor=lambda table: table.valor * detalhes['multiplicador'],

                        # Transformações ao nome do demonstrativo, se houver regex de transformação
                        demonstrativo=lambda table: (
                            table.demonstrativo.str.replace(
                                detalhes['demonstrativo_regex']['de'],
                                detalhes['demonstrativo_regex']['para'],
                                regex=True
                            )
                            if 'demonstrativo_regex' in detalhes
                            else table.demonstrativo
                        ),
                    )
                )
                for cat, detalhes in sinteticas.items()
            ]

            # Remove contas sintéticas vazias
            contas_sinteticas=[s for s in contas_sinteticas if len(s)>0]

            d.contabil = pandas.concat([d.contabil] + contas_sinteticas)

    return demonstrativos



def categorização(demonstrativos, contas_categorias, agrupamentos):
    """
    Categoriza cada tipo de conta, inclusive sintéticas, demonstrativo
    por demonstrativo. Vou mostrar um warning para contas que não consegui
    categorizar.
    """
    sem_categoria = None

    for _,d in demonstrativos.items():
        if hasattr(d,'contabil'):
            d.contabil = (
                d.contabil

                # Assinala categorias para cada conta
                .assign(
                    # Nova coluna 'categoria' com a categoria de cada conta
                    categoria = lambda table: (
                        table.conta
                        .map(
                            {
                                conta: categoria
                                for categoria,contas in contas_categorias.items()
                                for conta in contas
                            }
                        )
                    ),
                )
            )

            # Captura contas que não foram categorizadas para mostrar um
            # aviso adiante
            resto = (
                d.contabil
                .query("categoria.isna()")
                ["demonstrativo conta".split()]
            )

            sem_categoria = (
                resto
                if sem_categoria is None
                else pandas.concat([sem_categoria, resto])
            )

    # Mostra aviso com lista de contas que não foram categorizadas e por isso
    # não serão contabilizadas no relatório final
    if sem_categoria is not None and len(sem_categoria)>0:
        sem_categoria = (
            sem_categoria
            .drop_duplicates()
            .sort_values(['demonstrativo','conta'])
            .reset_index(drop=True)
        )

        logging.warning(
            "%d contas sem categoria e desconsideradas em relatórios:\n%s",
            len(sem_categoria),
            sem_categoria.to_markdown()
        )

    return demonstrativos



    """
    Categoriza cada tipo de conta e adiciona contas virtuais, demonstrativo
    por demonstrativo. Vou mostrar um warning para contas que não consegui
    categorizar.
    """
    contas_categorias = (
        pathlib.Path(contas_categorias).read_text()
        if contas_categorias is not None
        else """
            # Valores que me descontam para benefícios
            Co-participações:
                - 3179 VA - DESCONTO
                - 3781 Bradesco - Desconto Dependente
                - 3783 Bradesco - COPARTICIPAÇÃO TITULAR
                - 3784 BRADESCO - COPARTICIPAÇÃO DEPENDENT
                - 5321 Seguro de Vida Desc.Autorizado



            # Descontos do governo
            Impostos:
                - 5560 INSS
                - 9960 INSS 13Salário
                - 5500 IR Retido
                - 5250 IR Retido 13Sal
                - 5550 IR Retido Par Lucros


            # Horas extras
            Horas extras:
                - 1606 Horas Extras 70%
                - 3257 Banco de Horas 70%
                - 1804 Adicional Noturno 40 %
                - 0502 DSR (H.E./Adic.Not.)
                - 1611 Horas Extras 110%



            # Valores que são descontados do líquido mensal, mas que eu recebo de outros jeitos
            Alocações:
                - 5590 Prev. Privada Básica



            # Benefícios que recebo de outras formas, tangíveis e intangíveis
            Benefícios:
                - 999 Carro


                - ✨ Previdência patrocinadora:
                    multiplicador: -1
                    origem:
                        - 3913 Contrib.Patrocinadora
                    demonstrativo_regex:
                        de: ' \\(outros\\)$'
                        para: ''


                - ✨ FGTS recolhido:
                    multiplicador: -1
                    origem:
                        - 1330 FGTS RecMes - Remun
                        - 1331 FGTS RecMes - 13Sal
                    demonstrativo_regex:
                        de: ' \\(outros\\)$'
                        para: ''


                - ✨ Saúde dependente:
                    multiplicador: -10
                    origem:
                        - 3781 Bradesco - Desconto Dependente
                    demonstrativo_regex:
                        de: ' \\(outros\\)$'
                        para: ''





            # Benefícios que recebo em dinheiro mas que não fazem parte do salário em si
            Benefícios líquidos:
                - 3259 AJUDA DE CUSTO HOME OFFICE


                - ✨ Vale:
                    multiplicador: -10
                    origem:
                        - 3179 VA - DESCONTO
                    demonstrativo_regex:
                        de: ' \\(outros\\)$'
                        para: ''



            # Outros valores
            Bruto:
                - 0010 Salário Base
                - 2820 Adiant Quinzenal
                - 2821 Adiant Quinzenal
                - 0512 13º Salário - 2ª Parcela
                - 0508 13º Salário - Adiantamento
                - 0514 Desc. 13º Salário - Adiantamento
                - 0517 13º Salário - Média
                - 3066 PLR
        """
    )

    contas_categorias = types.SimpleNamespace(**yaml.safe_load(contas_categorias))

    sem_categoria = None

    # Extrai contas sintéticas de categorias, para que possamos calaculá-las
    sinteticas=dict()
    for categoria,contas in vars(contas_categorias).items():
        for i in range(len(contas)):
            if isinstance(contas[i], dict):
                sinteticas|=contas[i]
                contas[i]=next(iter(contas[i]))

    demonstrativos=calcula_sinteticas(demonstrativos, sinteticas)

    for _,d in demonstrativos.items():
        if hasattr(d,'contabil'):
            d.contabil = (
                d.contabil

                # Assinala categorias para cada conta
                .assign(
                    categoria = lambda table: (
                        table.conta
                        .map(
                            {
                                conta: categoria
                                for categoria,contas in vars(contas_categorias).items()
                                for conta in contas
                            }
                        )
                    )
                )
            )

            resto = (
                d.contabil
                .query("categoria.isna()")
                ["demonstrativo conta".split()]
            )

            sem_categoria = (
                resto
                if sem_categoria is None
                else pandas.concat([sem_categoria, resto])
            )

    if sem_categoria is not None and len(sem_categoria)>0:
        sem_categoria = (
            sem_categoria
            .drop_duplicates()
            .sort_values(['demonstrativo','conta'])
            .reset_index(drop=True)
        )

        logging.warning(
            "%d contas sem categoria:\n%s",
            len(sem_categoria),
            sem_categoria.to_markdown()
        )

    return demonstrativos





def medias_mensais_anualizadas(mensal,colunas,format=True):
    years = (
        mensal
        .set_index(mensal.index.to_period('M'))
        .resample('Y')
    )

    return (
        pandas.concat(
            [
                pandas.DataFrame(
                    years.get_group(year)
                    .apply('mean')
                )
                .T
                .assign(
                    meses=years.get_group(year).shape[0],
                )
                .set_index(pandas.Index([f'{year} ({years.get_group(year).shape[0]}m)']))
                .pipe(
                    lambda group:
                        (
                            group.assign(
                                **{
                                    f'{col} 13M': group[col]*group.meses/(group.meses+1)
                                    for col in group.columns
                                }
                            )[[item for x in colunas for item in (x, x + ' 13M')]]
                            if years.get_group(year).tail(1).index[0].month== 12 else group
                        )
                )
                for year in years.groups.keys()
            ]
        )
        # .drop(columns=["meses"])
        .T
        .rename_axis('Média mensal')
        .pipe(
            lambda table: (
                table.style.format('R$ {:,.2f}')
                if format else table
            )
        )

    )



def save_pickle(demonstrativos, folder=pathlib.Path()):
    with gzip.open(folder / 'demonstrativos.pkl.gz', 'wb') as f:
        pickle.dump(demonstrativos, f)



def load_pickle(folder=pathlib.Path()):
    compressed = folder / 'demonstrativos.pkl.gz'
    uncompressed = folder / 'demonstrativos.pkl'

    if compressed.exists():
        with gzip.open(compressed, 'rb') as f:
            return pickle.load(f)
    elif uncompressed.exists():
        with uncompressed.open('rb') as f:
            return pickle.load(f)
    else:
        return None



def save_pdf(demonstrativos, folder=pathlib.Path()):
    for _,d in demonstrativos.items():
        with (folder / f"{d.pagamento:%Y.%m.%d} {d.tipo}.pdf").open('wb') as f:
            f.write(d.pdf)



def sumario(contabilidade, agrupamentos, colunas, resample=None, format=True):
    """
    Faz sumarizações por demonstrativo (resample=None), por mês (resample='ME'),
    ou anual (resample='YE')
    Se format=True, retorna um DataFrame formatado.
    """

    return (
        contabilidade
        .dropna(subset=['categoria'])
        .groupby(by=['pagamento','demonstrativo','categoria'])
        .agg(
            valor=('valor','sum')
        )
        # Transpose sub-index categoria em colunas
        .unstack('categoria')

        # Remove linhas inteiramente vazias
        .replace(0, pandas.NA)
        .dropna(how='all')

        # Remove level of columns
        .pipe(lambda table: table.set_axis(table.columns.droplevel(0), axis=1))

        # Sem valor vira zero
        .fillna(0)

        # Calcula valores para grupos
        .assign(
            **{
                g: lambda table,cols=categorias: sum(table[c] for c in cols)
                for g,categorias in agrupamentos.items()
            }
        )

        # Índice mais inteligente
        ## Tira nome do demonstrativo do índice, para que possamos agrupar por mês
        .pipe(lambda table: table.reset_index(level=1, names=['pagamento','Demonstrativo']))
        ## Converte a data solta do índice em DatetimeIndex, para que possamos agrupar por mês
        .pipe(lambda table: table.set_axis(pandas.DatetimeIndex(table.index)))

        # Visão totalizada. Caso mensal=True, une todos os demonstrativos
        # daquele mês
        .pipe(
            lambda table: (
                table[colunas].resample(resample).sum()
                if resample
                else table
            )
        )

        .pipe(
            lambda table: (
                (
                    table.style.format('R$ {:,.2f}')
                    if resample
                    else table.style.format('R$ {:,.2f}', subset=colunas)
                )
                if format
                else table
            )
        )
    )



def sankey(sumário,agrupamentos):
    """
    Cria um gráfico Sankey com base no sumário de demonstrativos.
    sumário é um dict simples com categoria->valor.
    agrupamentos define como as categorias se agrupam em nós.
    """
    import plotly.graph_objects

    conexões=list()
    inode=list()
    inode_val=list()

    # Define as conexões de entrada e saída para cada nó.
    # Resultado é [(entrada1,nó1,valor1),(entrada2,nó1,valor2),(nó1,nó2,valor3),...]
    prev_node=None
    for node in agrupamentos:
        # Itera cada nó e monta suas conexões de entrada e saída.
        # Se o valor for negativo, caracteriza um fluxo de
        # saída do nó e acumula o valor para um ajuste posterior.
        # Se positivo, caracteriza um fluxo de entrada.
        ajustável = None
        ajuste = 0
        for cat in agrupamentos[node]:
            if sumário[cat]>=0:
                conexões.append((cat,node,sumário[cat]))
                ajustável = len(conexões)-1
            else:
                conexões.append((prev_node,cat,-sumário[cat]))
                ajuste += sumário[cat]
        if ajustável is not None:
            conexões[ajustável] = (
                conexões[ajustável][0],
                conexões[ajustável][1],
                conexões[ajustável][2] + ajuste
            )
        prev_node=node

    # Converte o nome do nó num índice numérico, do jeito que o plotly exige,
    # e adiciona o valor do nó na label
    for a in conexões:
        if a[0] not in inode:
            inode.append(a[0])
            inode_val.append(f"{a[0]}<br>R${sumário[a[0]]:0,.2f}")
    for a in conexões:
        if a[1] not in inode:
            inode.append(a[1])
            inode_val.append(f"{a[1]}<br>R${sumário[a[1]]:0,.2f}")

    return plotly.graph_objects.Figure(
        plotly.graph_objects.Sankey(
            arrangement = "fixed",
            valueformat = "0,.2f",
            # valueprefix = "R$ ",
            node=dict(
                label=inode_val,
                pad=200,
                thickness=20,
                sort="input"
            ),
            link=dict(
                source  = [inode.index(con[0]) for con in conexões],
                target  = [inode.index(con[1]) for con in conexões],
                value   = [con[2]              for con in conexões]
            ),
        )
    )



def gera_relatórios(demonstrativos,agrupamentos=None,colunas=None,legenda=None):
    relatórios=dict()

    total                                     = contabilidade_total(demonstrativos)

    relatórios["Contabilidade detalhada"]     = total

    if 'categoria' in total.columns:
        relatórios["Sumário por demonstrativo"]   = sumario(total,agrupamentos, colunas, format=True)
        relatórios["Sumário mensal"]              = sumario(total,agrupamentos, colunas, format=True, resample='ME')
        relatórios["Sumário anual" ]              = sumario(total,agrupamentos, colunas, format=True, resample='YE')
        relatórios["Médias mensais anualizadas"]  = medias_mensais_anualizadas(relatórios["Sumário mensal"].data, colunas, format=True)

        # Último relatório é o mais importante e deve aparecer primeiro
        relatórios = dict(reversed(list(relatórios.items())))

    if legenda is not None:
        relatórios['Legenda'] = pandas.DataFrame().assign(descrição=pandas.Series(legenda))

    return relatórios



def save_yaml(relatórios, folder=pathlib.Path()):
    class LiteralString(str):
        pass

    class LiteralDumper(yaml.SafeDumper):
        pass

    LiteralDumper.add_representer(
        LiteralString,
        lambda dumper, value: dumper.represent_scalar(
            'tag:yaml.org,2002:str',
            value,
            style='|'
        )
    )

    with (folder / "sumário.yaml").open('w') as f:
        yaml.dump(
            {
                nome: LiteralString(
                    (
                        relatórios[nome]
                        if isinstance(relatórios[nome], pandas.DataFrame)
                        else relatórios[nome].data
                    ).to_csv(index=True)
                )
                for nome in relatórios.keys()
            },
            f,
            Dumper=LiteralDumper,
            sort_keys=False,
            allow_unicode=True
        )



def save_xls(relatórios, folder=pathlib.Path()):
    with pandas.ExcelWriter(folder / "sumário.xlsx") as writer:
        for nome in relatórios.keys():
            if nome=="Legenda":
                relatórios[nome].to_excel(sheet_name=nome, excel_writer=writer, index=True, header=False)
            else:
                relatórios[nome].to_excel(sheet_name=nome, freeze_panes=(1,1), excel_writer=writer)



def cli_args():
    true_set=("1", "true", "yes")
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--adp-user",
        default=os.getenv("ADP_USER"),
        help="ADP username (default: $ADP_USER environment variable)",
    )
    parser.add_argument(
        "--adp-password",
        default=os.getenv("ADP_PASSWORD"),
        help="ADP password (default: $ADP_PASSWORD environment variable)",
    )
    parser.add_argument(
        "--start-year",
        type=int,
        default=os.getenv("ADP_SINCE"),
        help="Começa a extração a partir deste ano (default: $ADP_SINCE ou ano passado)",
    )
    parser.add_argument(
        "--headless",
        default=os.getenv("HEADLESS", "false").lower() in true_set,
        help="Executa Chromium sem interface gráfica ou dentro de um X11 Xvfb (--headless=xvfb) (o login ADP pode falhar; por padrão usa Xvfb; default: $HEADLESS ou falso)",
    )
    parser.add_argument(
        "--shortcut",
        action=argparse.BooleanOptionalAction,
        default=os.getenv("SHORTCUT", "false").lower() in true_set,
        help="Não usa o navegador, usa dados de um arquivo demonstrativos.pkl.gz previamente salvo (default: $SHORTCUT ou falso)",
    )
    parser.add_argument(
        "--html",
        action=argparse.BooleanOptionalAction,
        default=os.getenv("HTML", "true").lower() in true_set,
        help="Salva relatório HTML sumarizado (use --no-html para não salvar; default: $HTML ou salva sim)",
    )
    parser.add_argument(
        "--pdf",
        action=argparse.BooleanOptionalAction,
        default=os.getenv("PDF", "true").lower() in true_set,
        help="Salva PDFs dos demonstrativos (use --no-pdf para não salvar; default: $PDF ou salva sim)",
    )
    parser.add_argument(
        "--pickle",
        action=argparse.BooleanOptionalAction,
        default=os.getenv("PICKLE", "true").lower() in true_set,
        help="Salva arquivo Pickle com tudo o que foi extraido e dados processados (default: $PICKLE ou salva sim)",
    )
    parser.add_argument(
        "--excel",
        action=argparse.BooleanOptionalAction,
        default=os.getenv("EXCEL", "true").lower() in true_set,
        help="Salva planilha Excel com diversas visões (default: $EXCEL ou salva sim)",
    )
    parser.add_argument(
        "--contas",
        type=pathlib.Path,
        default=os.getenv("CONTAS",None),
        help="Arquivo YAML com nomes e características de contas que aparecem no demonstrativo (default: $CONTAS ou categorias padrão)",
    )
    parser.add_argument(
        "--output",
        type=pathlib.Path,
        default=os.getenv("OUTPUT", "./"),
        help="Pasta para escrever resultados (default: $OUTPUT ou pasta atual)",
    )
    parser.add_argument(
        "-m", "--mascara",
        action=argparse.BooleanOptionalAction,
        default=os.getenv("MASCARA", "false").lower() in true_set,
        help="Mascara/esconde valores proporcionais, para efeito de apresentação",
    )
    parser.add_argument(
        "-d", "--debug",
        action=argparse.BooleanOptionalAction,
        default=os.getenv("DEBUG", "false").lower() in true_set,
        help="Debug mode",
    )

    args,_ = parser.parse_known_args()

    if not args.adp_user:
        parser.error("--adp-user ou $ADP_USER é mandatório")
    if not args.adp_password:
        parser.error("--adp-password ou $ADP_PASSWORD é mandatório")
    if not args.start_year:
        args.start_year=datetime.date.today().year - 1

    args.output.mkdir(parents=True, exist_ok=True)

    return args



def estruturas(grupos_categorias_contas):
    """
    Extrai das contas.yaml 4 estruturas de dados que serão usadas em relatórios
    - colunas: as colunas do relatório final
    - sinteticas: contas inexistentes nos demonstrativos mas que serão sinteticamente
        calculadas segundo regras que também serão extraídas
    - categorias_contas: categorias e cada conta que faz parte dela
    - agrupamentos: agrupamentos maiores e quais categorias as compõe
    - legenda: legenda de cada coluna do relatório final
    """

    colunas = list(grupos_categorias_contas.keys())

    sinteticas = {
        conta: config
        for categoria in grupos_categorias_contas.values()
        for item in categoria.get('contas', []) if isinstance(item, dict)
        for conta, config in item.items() if isinstance(config, dict) and 'origem' in config
    }

    categorias_contas = {
        cat: [
            c if isinstance(c, str) else list(c.keys())[0]
            for c in item['contas']
        ]
        for cat,item in grupos_categorias_contas.items() if 'contas' in item
    }

    agrupamentos = {
        grp: item['categorias']
        for grp,item in grupos_categorias_contas.items() if 'categorias' in item
    }

    contas_nao_mascaraveis = [
        conta
        for grupo in grupos_categorias_contas.values()
        for item in grupo.get('contas', [])
        for conta, config in (
            item.items() if isinstance(item, dict)
            else [(item, {})]
        ) if config.get('proporcional', True) is False
    ]

    legenda = {
        col: item['desc']
        for col,item in grupos_categorias_contas.items() if 'desc' in item
    }

    return colunas, sinteticas, categorias_contas, agrupamentos, contas_nao_mascaraveis, legenda



def main():
    global debug

    dotenv.load_dotenv()

    args=cli_args()
    debug=args.debug
    logging.basicConfig(level=logging.DEBUG if debug else logging.INFO)
    logging.getLogger("urllib3.connectionpool").setLevel(logging.WARNING)

    # Tenta usar um cache antigo
    demonstrativos=load_pickle(args.output)

    if not args.shortcut:
        driver=get_browser_chrome(args.headless)
        adp_login(driver,usuario=args.adp_user,senha=args.adp_password)
        adp_go_demonstrativos(driver)

        demonstrativos = adp_iterate_demonstrativos(driver, args.start_year, demonstrativos)

    demonstrativos = contabil(demonstrativos)

    if args.pickle:
        save_pickle(demonstrativos, folder=args.output)

    if args.pdf:
        save_pdf(demonstrativos, folder=args.output)


    # Após o básico (PDFs etc), usaremos a semântica de contas para
    # calcular sumarizações...

    (colunas, sinteticas, categorias_contas, agrupamentos, contas_nao_mascaraveis, legenda) = (None,None,None,None,None,None)

    if args.contas:
        (colunas, sinteticas, categorias_contas, agrupamentos, contas_nao_mascaraveis, legenda) = estruturas(
            yaml.safe_load(
                pathlib.Path(args.contas).read_text()
            )
        )

        logging.debug("Contas sintéticas:\n%s", pprint.pformat(sinteticas))
        logging.debug("Categorias de contas:\n%s", pprint.pformat(categorias_contas))
        logging.debug("Grandes agrupamentos:\n%s", pprint.pformat(agrupamentos))
        logging.debug("Contas em que não se aplica mascaramento:\n%s", pprint.pformat(contas_nao_mascaraveis))

        if args.mascara:
            demonstrativps = mascaramento(demonstrativos,contas_nao_mascaraveis)

        demonstrativos = calcula_sinteticas(demonstrativos, sinteticas)

        demonstrativos = categorização(demonstrativos, categorias_contas, agrupamentos)
    else:
        logging.warning("Estrutura de contas não foi passada com `--contas`. Relatório será muito limitado.")
        legenda = None

    relatórios = gera_relatórios(demonstrativos,agrupamentos,colunas,legenda)

    save_yaml(relatórios, folder=args.output)
    
    if args.pickle:
        # Salva pickle novamente, mas agora com as contas
        save_pickle(demonstrativos, folder=args.output)

    if args.excel:
        save_xls(relatórios, folder=args.output)

    return demonstrativos



if __name__ == "__main__":
    main()

