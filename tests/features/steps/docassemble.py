import time
import os
import re
import json
import shutil
from random import randint, random
from behave import step, use_step_matcher  # pylint: disable=import-error,no-name-in-module
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException

use_step_matcher('re')

number_from_ordinal = {'first': 1,
                       'second': 2,
                       'third': 3,
                       'fourth': 4,
                       'fifth': 5,
                       'sixth': 6,
                       'seventh': 7,
                       'eighth': 8,
                       'ninth': 9,
                       'tenth': 10}


def do_wait(context):
    if context.wait_seconds > 0:
        if context.wait_seconds > 3:
            time.sleep(context.wait_seconds + randint(-2, 2))
        else:
            time.sleep(context.wait_seconds)


@step(r'I spend at least (?P<secs>[0-9]+) seconds? on each page')
def change_wait_seconds(context, secs):
    context.wait_seconds = float(secs)


@step(r'I switch to dark mode')
def switch_to_dark_mode(context):
    context.browser.get(context.da_path + "/dark_mode")


@step(r'I click inside the signature area')
def click_inside(context):
    elem = WebDriverWait(context.browser, 10).until(
        EC.presence_of_element_located((By.ID, "dasigcanvas"))
    )
    action = ActionChains(context.browser)
    action.move_to_element_with_offset(elem, 20, 20)
    action.click()
    action.perform()
    action.move_to_element_with_offset(elem, 20, 40)
    action.click()
    action.perform()
    action.move_to_element_with_offset(elem, 40, 40)
    action.click()
    action.perform()
    action.move_to_element_with_offset(elem, 40, 20)
    action.click()
    action.perform()


@step(r'I am using the server "(?P<server>[^"]+)"')
def using_server(context, server):
    context.da_path = re.sub(r'/+$', r'', server)


@step(r'I log in with "(?P<username>[^"]+)" and "(?P<password>[^"]+)"')
def login(context, username, password):
    context.browser.get(context.da_path + "/user/sign-in")
    context.browser.wait_for_it()
    elem = context.browser.find_element(By.ID, context.browser.find_element(By.XPATH, '//label[text()="Email"]').get_attribute("for"))
    elem.clear()
    elem.send_keys(username)
    elem = context.browser.find_element(By.ID, context.browser.find_element(By.XPATH, '//label[text()="Password"]').get_attribute("for"))
    elem.clear()
    elem.send_keys(password)
    context.browser.find_element(By.XPATH, '//button[text()="Sign in"]').click()
    context.browser.wait_for_it()


@step(r'I upload the file "(?P<value>[^"]*)"')
def do_upload(context, value):
    time.sleep(2)
    div = context.browser.find_element(By.CSS_SELECTOR, 'div.btn-file')
    context.browser.execute_script('arguments[0].style = ""; arguments[0].style.position = "inherit";', div)
    span = context.browser.find_element(By.CSS_SELECTOR, 'span.hidden-xs')
    context.browser.execute_script('arguments[0].style = ""; arguments[0].style.display = "none";', span)
    elem = context.browser.find_element(By.CSS_SELECTOR, 'input[type="file"]')
    context.browser.execute_script('arguments[0].style = ""; arguments[0].style.display = "block"; arguments[0].style.visibility = "visible"; arguments[0].style.opacity = "100";', elem)
    elem.clear()
    elem.send_keys(value)
    time.sleep(2)


@step(r'I set the text area to "(?P<value>[^"]*)"')
def set_text_area(context, value):
    elem = context.browser.find_element(By.XPATH, "//textarea")
    elem.clear()
    elem.send_keys(value)


@step(r'If I see it, I will click the link "(?P<link_name>[^"]+)"')
def click_link_if_exists(context, link_name):
    do_wait(context)
    try:
        try:
            context.browser.find_element(By.XPATH, '//a[text()="' + link_name + '"]').click()
            context.browser.wait_for_it()
        except:
            link_name += ' '
            context.browser.find_element(By.XPATH, '//a[text()="' + link_name + '"]').click()
            context.browser.wait_for_it()
    except:
        pass


@step(r'I wait forever')
def wait_forever(context):
    time.sleep(999999)
    context.browser.wait_for_it()


@step(r'I launch the interview "(?P<interview_name>[^"]+)"')
def launch_interview(context, interview_name):
    context.browser.get(context.da_path + "/interview?i=" + interview_name + '&reset=2')
    time.sleep(1)


@step(r'I start the interview "(?P<interview_name>[^"]+)"')
def start_interview(context, interview_name):
    do_wait(context)
    context.interview_name = interview_name
    context.browser.get(context.da_path + "/interview?i=" + interview_name + '&reset=2')
    context.browser.wait_for_it()
    elems = context.browser.find_elements(By.XPATH, '//title[text()="Error"]')
    assert len(elems) == 0


@step(r'I start the possibly error-producing interview "(?P<interview_name>[^"]+)"')
def start_error_interview(context, interview_name):
    do_wait(context)
    context.browser.get(context.da_path + "/interview?i=" + interview_name + '&reset=2')
    context.browser.wait_for_it()


@step(r'I reload the screen')
def reload_screen(context):
    do_wait(context)
    context.browser.get(re.sub(r'\#.*', '', context.browser.current_url))
    context.browser.wait_for_it()


@step(r'I click the back button')
def click_back_button(context):
    do_wait(context)
    context.browser.find_element(By.CSS_SELECTOR, 'button.dabackicon').click()
    context.browser.wait_for_it()


@step(r'I click the question back button')
def click_question_back_button(context):
    do_wait(context)
    context.browser.find_element(By.CSS_SELECTOR, '.daquestionbackbutton').click()
    context.browser.wait_for_it()


@step(r'I click the button "(?P<button_name>[^"]+)"')
def click_button(context, button_name):
    try:
        context.browser.find_element(By.ID, 'daMainQuestion').click()
    except:
        pass
    do_wait(context)
    success = False
    try:
        element = context.browser.find_element(By.XPATH, '//button[text()="' + button_name + '"]')
        context.browser.execute_script('$(arguments[0]).click()', element)
        success = True
    except:
        pass
    if not success:
        for elem in context.browser.find_elements(By.XPATH, '//a[text()="' + button_name + '"]'):
            if elem.is_displayed():
                try:
                    context.browser.execute_script('$(arguments[0]).click()', elem)
                    success = True
                except:
                    pass
                if success:
                    break
    if not success:
        try:
            elem = context.browser.find_element(By.XPATH, '//button/span[text()="' + button_name + '"]')
            context.browser.execute_script('$(arguments[0]).click()', elem)
            success = True
        except:
            pass
    assert success
    context.browser.wait_for_it()


@step(r'I click the (?P<ordinal>first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth) button "(?P<button_name>[^"]+)"')
def click_nth_button(context, ordinal, button_name):
    try:
        context.browser.find_element(By.ID, 'daMainQuestion').click()
    except:
        pass
    do_wait(context)
    success = False
    try:
        context.browser.find_element(By.XPATH, '(//button[text()="' + button_name + '"])[' + str(number_from_ordinal[ordinal]) + ']').click()
        success = True
    except:
        pass
    if not success:
        try:
            context.browser.find_element(By.XPATH, '(//button/span[text()="' + button_name + '"])[' + str(number_from_ordinal[ordinal]) + ']').click()
            success = True
        except:
            pass
    assert success
    context.browser.wait_for_it()


@step(r'I click the "(?P<button_name>[^"]+)" button')
def click_button_post(context, button_name):
    do_wait(context)
    success = False
    try:
        context.browser.find_element(By.XPATH, '//button[text()="' + button_name + '"]').click()
        success = True
    except:
        pass
    if not success:
        try:
            context.browser.find_element(By.XPATH, '//button/span[text()="' + button_name + '"]').click()
            success = True
        except:
            pass
    if not success:
        for elem in context.browser.find_elements(By.XPATH, '//a[text()="' + button_name + '"]'):
            try:
                elem.click()
                success = True
            except:
                pass
            if success:
                break
    assert success
    context.browser.wait_for_it()


@step(r'I click the link "(?P<link_name>[^"]+)"')
def click_link(context, link_name):
    try:
        elem = WebDriverWait(context.browser, 10).until(
            EC.element_to_be_clickable((By.XPATH, '//a[text()="' + link_name + '"]'))
        )
        elem.click()
    except:
        link_name += " "
        elem = WebDriverWait(context.browser, 10).until(
            EC.element_to_be_clickable((By.XPATH, '//a[text()="' + link_name + '"]'))
        )
        elem.click()
    context.browser.wait_for_it()


@step(r'I click the help icon for "(?P<link_name>[^"]+)"')
def click_help_icon_link(context, link_name):
    do_wait(context)
    context.browser.find_element(By.XPATH, '//label[text()="' + link_name + '"]/a').click()
    context.browser.wait_for_it()


@step(r'I select "(?P<link_name>[^"]+)" from the menu')
def menu_select(context, link_name):
    do_wait(context)
    try:
        context.browser.find_element(By.CSS_SELECTOR, '#damobile-toggler').click()
    except:
        context.browser.find_element(By.CSS_SELECTOR, 'a.dropdown-toggle').click()
    time.sleep(0.5)
    context.browser.find_element(By.XPATH, '//a[text()="' + link_name + '"]').click()
    context.browser.wait_for_it()


@step(r'I go to the help screen')
def click_help_tab(context):
    do_wait(context)
    context.browser.find_element(By.ID, 'dahelptoggle').click()
    time.sleep(0.5)
    context.browser.wait_for_it()


@step(r'I go back to the question screen')
def click_back_to_question_button(context):
    do_wait(context)
    context.browser.find_element(By.ID, 'dabackToQuestion').click()
    time.sleep(0.5)
    context.browser.wait_for_it()


@step(r'I click the (?P<ordinal>first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth) link "(?P<link_name>[^"]+)"')
def click_nth_link(context, ordinal, link_name):
    do_wait(context)
    try:
        context.browser.find_element(By.XPATH, '(//a[text()="' + link_name + '"])[' + str(number_from_ordinal[ordinal]) + ']').click()
    except:
        try:
            context.browser.find_element(By.XPATH, '(//a/span[text()="' + link_name + '"])[' + str(number_from_ordinal[ordinal]) + ']').click()
        except:
            link_name += " "
            try:
                context.browser.find_element(By.XPATH, '(//a[text()="' + link_name + '"])[' + str(number_from_ordinal[ordinal]) + ']').click()
            except:
                context.browser.find_element(By.XPATH, '(//a/span[text()="' + link_name + '"])[' + str(number_from_ordinal[ordinal]) + ']').click()
    context.browser.wait_for_it()


@step(r'I should see the phrase "(?P<phrase>[^"]+)"')
def see_phrase(context, phrase):
    take_screenshot(context)
    assert not context.browser.text_present('Show variables and values')
    assert context.browser.text_present(phrase)
    if context.check_json:
        context.browser.execute_script("window.open('');")
        context.browser.switch_to.window(context.browser.window_handles[1])
        context.browser.get(context.da_path + "/interview?i=" + context.interview_name + '&json=1')
        assert "<!DOCTYPE html>" not in context.browser.page_source
        context.browser.close()
        context.browser.switch_to.window(context.browser.window_handles[0])


@step(r'I should explicitly see the phrase "(?P<phrase>[^"]+)"')
def see_phrase_explicitly(context, phrase):
    take_screenshot(context)
    assert context.browser.text_present(phrase)


@step(r'I should not see the phrase "(?P<phrase>[^"]+)"')
def not_see_phrase(context, phrase):
    assert not context.browser.text_present(phrase)


@step("I should see the phrase '(?P<phrase>[^']+)'")
def see_phrase_sq(context, phrase):
    assert context.browser.text_present(phrase)


@step("I should not see the phrase '(?P<phrase>[^']+)'")
def not_see_phrase_sq(context, phrase):
    assert not context.browser.text_present(phrase)


@step(r'I set "(?P<label>[^"]+)" to "(?P<value>[^"]*)"')
def set_field(context, label, value):
    try:
        try:
            elem = context.browser.find_element(By.ID, context.browser.find_element(By.XPATH, '//label[text()="' + label + '"]').get_attribute("for"))
        except:
            elem = context.browser.find_element(By.ID, context.browser.find_element(By.XPATH, '(//label//a[text()="' + label + '"])/parent::label').get_attribute("for"))
    except:
        label += " "
        try:
            elem = context.browser.find_element(By.ID, context.browser.find_element(By.XPATH, '//label[text()="' + label + '"]').get_attribute("for"))
        except:
            elem = context.browser.find_element(By.ID, context.browser.find_element(By.XPATH, '(//label//a[text()="' + label + '"])/parent::label').get_attribute("for"))
    # try:
    elem.clear()
    # except:
    #     pass
    elem.send_keys(value)


@step(r'I set the (?P<ordinal>first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth) "(?P<label>[^"]+)" to "(?P<value>[^"]*)"')
def set_nth_field(context, ordinal, label, value):
    try:
        try:
            elem = context.browser.find_element(By.ID, context.browser.find_element(By.XPATH, '(//label[text()="' + label + '"])[' + str(number_from_ordinal[ordinal]) + ']').get_attribute("for"))
        except:
            elem = context.browser.find_element(By.ID, context.browser.find_element(By.XPATH, '(//label//a[text()="' + label + '"])[' + str(number_from_ordinal[ordinal]) + ']/parent::label').get_attribute("for"))
    except:
        label += " "
        try:
            elem = context.browser.find_element(By.ID, context.browser.find_element(By.XPATH, '(//label[text()="' + label + '"])[' + str(number_from_ordinal[ordinal]) + ']').get_attribute("for"))
        except:
            elem = context.browser.find_element(By.ID, context.browser.find_element(By.XPATH, '(//label//a[text()="' + label + '"])[' + str(number_from_ordinal[ordinal]) + ']/parent::label').get_attribute("for"))
    try:
        elem.clear()
    except:
        pass
    elem.send_keys(value)
    elem.send_keys("\t")


@step(r'I select "(?P<value>[^"]+)" in the combobox')
def set_combobox(context, value):
    togglers = context.browser.find_elements(By.XPATH, "//button[contains(@class, 'dacomboboxtoggle')]")
    assert len(togglers) > 0
    togglers[0].click()
    time.sleep(0.5)
    found = False
    for elem in context.browser.find_elements(By.CSS_SELECTOR, "div.combobox-container .dropdown-item"):
        if elem.text == value:
            found = True
            elem.click()
            break
    assert found


@step(r'I set the combobox text to "(?P<value>[^"]*)"')
def set_combobox_text(context, value):
    elem = context.browser.find_element(By.CSS_SELECTOR, "div.combobox-container input[type='text']")
    try:
        elem.clear()
    except:
        pass
    elem.send_keys(value)


@step(r'I select "(?P<value>[^"]+)" from the combobox dropdown')
def select_combobox_option(context, value):
    found = False
    for elem in context.browser.find_elements(By.CSS_SELECTOR, "div.combobox-container .dropdown-item"):
        if elem.text == value:
            found = True
            elem.click()
            break
    assert found


@step(r'I select "(?P<value>[^"]+)" as the "(?P<label>[^"]+)"')
def select_option(context, value, label):
    try:
        elem = context.browser.find_element(By.ID, context.browser.find_element(By.XPATH, '//label[text()="' + label + '"]').get_attribute("for"))
    except:
        label += " "
        elem = context.browser.find_element(By.ID, context.browser.find_element(By.XPATH, '//label[text()="' + label + '"]').get_attribute("for"))
    found = False
    for option in elem.find_elements(By.TAG_NAME, 'option'):
        if option.text == value:
            found = True
            option.click()
            break
    assert found


@step(r'I select "(?P<value>[^"]+)" as the (?P<ordinal>first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth) "(?P<label>[^"]+)"')
def select_nth_option(context, value, ordinal, label):
    try:
        elem = context.browser.find_element(By.ID, context.browser.find_element(By.XPATH, '(//label[text()="' + label + '"])[' + str(1+2*(number_from_ordinal[ordinal] - 1)) + ']').get_attribute("for"))
    except:
        label += " "
        elem = context.browser.find_element(By.ID, context.browser.find_element(By.XPATH, '(//label[text()="' + label + '"])[' + str(1+2*(number_from_ordinal[ordinal] - 1)) + ']').get_attribute("for"))
    found = False
    for option in elem.find_elements(By.TAG_NAME, 'option'):
        if option.text == value:
            found = True
            option.click()
            break
    assert found


@step(r'I choose "(?P<value>[^"]+)"')
def select_option_from_only_select(context, value):
    elem = context.browser.find_element(By.XPATH, '//select')
    for option in elem.find_elements(By.TAG_NAME, 'option'):
        if option.text == value:
            option.click()
            break


@step(r'I wait (?P<seconds>[\d\.]+) seconds?')
def wait_seconds(context, seconds):
    time.sleep(float(seconds) + random())
    context.browser.wait_for_it()


@step(r'I should see that "(?P<label>[^"]+)" is "(?P<value>[^"]+)"')
def value_of_field(context, label, value):
    try:
        elem = context.browser.find_element(By.ID, context.browser.find_element(By.XPATH, '//label[text()="' + label + '"]').get_attribute("for"))
    except:
        label += " "
        elem = context.browser.find_element(By.ID, context.browser.find_element(By.XPATH, '//label[text()="' + label + '"]').get_attribute("for"))
    assert elem.get_attribute("value") == value


@step(r'I set the text box to "(?P<value>[^"]*)"')
def set_text_box(context, value):
    elem = context.browser.find_element(By.XPATH, "//input[contains(@alt, 'Input box')]")
    try:
        elem.clear()
    except:
        pass
    elem.send_keys(value)


@step(r'I set text box (?P<num>[0-9]+) to "(?P<value>[^"]*)"')
def set_text_box_alt(context, num, value):
    num = int(num) - 1
    elems = context.browser.find_elements(By.XPATH, "//input[contains(@alt, 'Input box')]")
    try:
        elems[num].clear()
    except:
        pass
    elems[num].send_keys(value)


@step(r'I click the "(?P<option>[^"]+)" option under "(?P<label>[^"]+)"')
def set_mc_option_under(context, option, label):
    try:
        div = context.browser.find_element(By.XPATH, '//div[contains(@class, "da-legend")][text()="' + label + '"]/following-sibling::div')
    except:
        label += " "
        div = context.browser.find_element(By.XPATH, '//div[contains(@class, "da-legend")][text()="' + label + '"]/following-sibling::div')
    try:
        span = div.find_element(By.XPATH, './/span[text()="' + option + '"]')
    except:
        span = div.find_element(By.XPATH, './/span[text()[contains(.,"' + option + '")]]')
    option_label = span.find_element(By.XPATH, "..")
    option_label.click()


@step(r'I click the "(?P<choice>[^"]+)" option')
def set_mc_option(context, choice):
    try:
        span_elem = context.browser.find_element(By.XPATH, '//form[@id="daform"]//span[text()="' + choice + '"]')
    except NoSuchElementException:
        span_elem = context.browser.find_element(By.XPATH, '//form[@id="daform"]//span[text()[contains(.,"' + choice + '")]]')
    label_elem = span_elem.find_element(By.XPATH, "..")
    label_elem.click()


@step(r'I click the option "(?P<option>[^"]+)" under "(?P<label>[^"]+)"')
def set_mc_option_under_pre(context, option, label):
    try:
        div = context.browser.find_element(By.XPATH, '//div[contains(@class, "da-legend")][text()="' + label + '"]/following-sibling::div')
    except:
        label += " "
        div = context.browser.find_element(By.XPATH, '//div[contains(@class, "da-legend")][text()="' + label + '"]/following-sibling::div')
    try:
        span = div.find_element(By.XPATH, './/span[text()="' + option + '"]')
    except:
        span = div.find_element(By.XPATH, './/span[text()[contains(.,"' + option + '")]]')
    option_label = span.find_element(By.XPATH, "..")
    option_label.click()


@step(r'I click the option "(?P<choice>[^"]+)"')
def set_mc_option_pre(context, choice):
    try:
        span_elem = context.browser.find_element(By.XPATH, '//span[text()="' + choice + '"]')
    except NoSuchElementException:
        span_elem = context.browser.find_element(By.XPATH, '//span[text()[contains(.,"' + choice + '")]]')
    label_elem = span_elem.find_element(By.XPATH, "..")
    label_elem.click()


@step(r'I click the (?P<ordinal>first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth) option "(?P<choice>[^"]+)"')
def set_nth_mc_option_pre(context, ordinal, choice):
    try:
        span_elem = context.browser.find_element(By.XPATH, '(//span[text()="' + choice + '"])[' + str(number_from_ordinal[ordinal]) + ']')
    except NoSuchElementException:
        span_elem = context.browser.find_element(By.XPATH, '(//span[text()[contains(.,"' + choice + '")]])[' + str(number_from_ordinal[ordinal]) + ']')
    label_elem = span_elem.find_element(By.XPATH, "..")
    label_elem.click()
    # span_elem.click()


@step(r'I should see "(?P<title>[^"]+)" as the title of the page')
def title_of_page(context, title):
    assert context.browser.title == title


@step(r'I should see "(?P<url>[^"]+)" as the URL of the page')
def url_of_page(context, url):
    assert context.browser.current_url == url


@step(r'I exit by clicking "(?P<button_name>[^"]+)"')
def exit_button(context, button_name):
    do_wait(context)
    success = False
    try:
        context.browser.find_element(By.XPATH, '//button[text()="' + button_name + '"]').click()
        success = True
    except:
        pass
    if not success:
        try:
            context.browser.find_element(By.XPATH, '//button/span[text()="' + button_name + '"]').click()
            success = True
        except:
            pass
    time.sleep(1.0)


@step(r'I save a screenshot to "(?P<filename>[^"]+)"')
def save_screenshot(context, filename):
    context.browser.get_screenshot_as_file(filename)


@step(r'I set the window size to (?P<xdimen>[0-9]+)x(?P<ydimen>[0-9]+)')
def change_window_size(context, xdimen, ydimen):
    context.browser.set_window_size(xdimen, ydimen)


@step(r'I unfocus')
def unfocus(context):
    elem = WebDriverWait(context.browser, 10).until(
        EC.element_to_be_clickable((By.ID, 'daMainQuestion'))
    )
    context.browser.execute_script("document.activeElement.blur();")


@step(r'I click the final link "(?P<link_name>[^"]+)"')
def finally_click_link(context, link_name):
    do_wait(context)
    try:
        context.browser.find_element(By.XPATH, '//a[text()="' + link_name + '"]').click()
    except:
        link_name += " "
        context.browser.find_element(By.XPATH, '//a[text()="' + link_name + '"]').click()


@step(r'I screenshot the page')
def save_screenshot_page(context):
    take_screenshot(context)


@step(r'I want to store screenshots in the folder "(?P<directory>[^"]+)"')
def save_screenshot_folders(context, directory):
    if context.headless:
        if os.path.isdir(directory):
            shutil.rmtree(directory)
        os.makedirs(directory, exist_ok=True)
        context.screenshot_folder = directory
        context.screenshot_number = 0


def take_screenshot(context):
    if context.headless and context.screenshot_folder:
        context.screenshot_number += 1
        elem = context.browser.find_element(By.ID, "dabody")
        context.browser.set_window_size(1005, elem.size["height"] + 150)
        context.browser.get_screenshot_as_file(os.path.join(context.screenshot_folder, "%05d.png") % (context.screenshot_number,))
        context.browser.execute_script("window.open('');")
        context.browser.switch_to.window(context.browser.window_handles[1])
        context.browser.get(context.da_path + "/interview?i=" + context.interview_name + '&json=1')
        with open(os.path.join(context.screenshot_folder, "%05d.json") % (context.screenshot_number,), "w", encoding='utf-8') as f:
            the_json = json.loads(re.sub(r'^[^{]*{', '{', re.sub(r'</pre></body></html>$', '', context.browser.page_source)).strip())
            f.write(json.dumps(the_json, indent=1))
        context.browser.close()
        context.browser.switch_to.window(context.browser.window_handles[0])


@step(r'I click the (?P<ordinal>first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth) choice help')
def click_nth_choice_help(context, ordinal):
    context.browser.find_element(By.XPATH, '(//div[contains(@class, "dachoicehelp")])[' + str(number_from_ordinal[ordinal]) + ']').click()


@step(r'I click accept in the alert')
def accept_alert(context):
    time.sleep(1)
    context.browser.switch_to.alert.accept()


@step(r'I switch to the new tab')
def switch_tab(context):
    context.browser.switch_to.window(context.browser.window_handles[-1])


@step(r'I close the tab')
def close_tab(context):
    context.browser.close()
    context.browser.switch_to.window(context.browser.window_handles[0])


@step(r'I scroll to the bottom')
def scroll_bottom(context):
    context.browser.execute_script("window.scrollTo(0,document.body.scrollHeight)")


@step(r'I upload the test file "(?P<filename>[^"]+)"')
def upload_test_file(context, filename):
    import os
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    test_dir = os.path.dirname(base_dir)
    file_path = os.path.join(test_dir, filename)
    
    time.sleep(1)
    try:
        div = WebDriverWait(context.browser, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'div.btn-file'))
        )
    except:
        div = context.browser.find_element(By.CSS_SELECTOR, 'div.btn-file')
    
    context.browser.execute_script('arguments[0].style = ""; arguments[0].style.position = "inherit";', div)
    
    try:
        elem = WebDriverWait(context.browser, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'input[type="file"]'))
        )
    except:
        elem = context.browser.find_element(By.CSS_SELECTOR, 'input[type="file"]')
    
    context.browser.execute_script(
        'arguments[0].style = ""; arguments[0].style.display = "block"; '
        'arguments[0].style.visibility = "visible"; arguments[0].style.opacity = "100";', 
        elem
    )
    
    try:
        elem.clear()
    except:
        pass
    
    elem.send_keys(file_path)
    
    WebDriverWait(context.browser, 10).until(
        lambda driver: len(driver.find_elements(By.CSS_SELECTOR, ".file-preview-frame")) > 0
    )
    context.browser.wait_for_it()


@step(r'the file preview thumbnail is visible')
def file_preview_thumbnail_visible(context):
    try:
        thumbnail = WebDriverWait(context.browser, 10).until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, ".file-preview-frame"))
        )
        assert thumbnail.is_displayed(), "File preview thumbnail is not visible"
    except:
        thumbnails = context.browser.find_elements(By.CSS_SELECTOR, ".file-preview-frame")
        assert len(thumbnails) > 0, "No file preview thumbnails found"
        assert thumbnails[0].is_displayed(), "File preview thumbnail is not displayed"


@step(r'I click the zoom button to open preview')
def click_zoom_button(context):
    try:
        zoom_button = WebDriverWait(context.browser, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, ".kv-file-zoom"))
        )
        zoom_button.click()
    except:
        zoom_button = context.browser.find_element(By.CSS_SELECTOR, ".kv-file-zoom")
        context.browser.execute_script("arguments[0].click();", zoom_button)
    
    WebDriverWait(context.browser, 10).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".file-zoom-dialog"))
    )
    context.browser.wait_for_it()


@step(r'the preview modal should be visible')
def preview_modal_visible(context):
    modal = WebDriverWait(context.browser, 10).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".file-zoom-dialog"))
    )
    modal_classes = modal.get_attribute("class")
    assert "show" in modal_classes or "in" in modal_classes, \
        f"Preview modal is not visible. Classes: {modal_classes}"


@step(r'the preview should contain "(?P<text>[^"]+)"')
def preview_should_contain(context, text):
    modal = WebDriverWait(context.browser, 10).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".file-zoom-dialog"))
    )
    WebDriverWait(context.browser, 10).until(
        lambda driver: text in modal.find_element(By.CSS_SELECTOR, ".kv-zoom-caption").text
        or text in modal.get_attribute("innerHTML")
    )
    modal_html = modal.get_attribute("innerHTML")
    caption_text = modal.find_element(By.CSS_SELECTOR, ".kv-zoom-caption").text
    assert text in modal_html or text in caption_text, \
        f"Preview should contain '{text}'. Caption: '{caption_text}'"


@step(r'the preview should NOT contain "(?P<text>[^"]+)"')
def preview_should_not_contain(context, text):
    modal = WebDriverWait(context.browser, 10).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".file-zoom-dialog"))
    )
    modal_html = modal.get_attribute("innerHTML")
    caption_text = modal.find_element(By.CSS_SELECTOR, ".kv-zoom-caption").text
    assert text not in modal_html and text not in caption_text, \
        f"Preview should NOT contain '{text}'. Found in: {modal_html[:200] if text in modal_html else caption_text}"


@step(r'I click the preview close button')
def click_preview_close_button(context):
    try:
        close_button = WebDriverWait(context.browser, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, ".btn-kv-close"))
        )
        close_button.click()
    except:
        close_button = context.browser.find_element(By.CSS_SELECTOR, ".btn-kv-close")
        context.browser.execute_script("arguments[0].click();", close_button)
    
    WebDriverWait(context.browser, 10).until(
        EC.invisibility_of_element_located((By.CSS_SELECTOR, ".file-zoom-dialog.show"))
    )
    context.browser.wait_for_it()


@step(r'the preview modal should be hidden')
def preview_modal_hidden(context):
    def modal_is_hidden(driver):
        try:
            modal = driver.find_element(By.CSS_SELECTOR, ".file-zoom-dialog")
            modal_classes = modal.get_attribute("class")
            return "show" not in modal_classes and "in" not in modal_classes
        except:
            return True
    
    WebDriverWait(context.browser, 10).until(modal_is_hidden)
    
    modal = context.browser.find_element(By.CSS_SELECTOR, ".file-zoom-dialog")
    modal_classes = modal.get_attribute("class")
    assert "show" not in modal_classes and "in" not in modal_classes, \
        f"Preview modal is still visible. Classes: {modal_classes}"


@step(r'the preview content should be cleared')
def preview_content_cleared(context):
    modal = context.browser.find_element(By.CSS_SELECTOR, ".file-zoom-dialog")
    kv_zoom_body = modal.find_element(By.CSS_SELECTOR, ".kv-zoom-body")
    kv_zoom_caption = modal.find_element(By.CSS_SELECTOR, ".kv-zoom-caption")
    
    body_html = kv_zoom_body.get_attribute("innerHTML").strip()
    caption_text = kv_zoom_caption.text.strip()
    
    assert body_html == "" or "file-zoom-detail" not in body_html, \
        f"Preview body content not cleared: {body_html[:100]}"
    assert caption_text == "", f"Preview caption not cleared: '{caption_text}'"


@step(r'the preview state should be fully cleared')
def preview_state_fully_cleared(context):
    modal = context.browser.find_element(By.CSS_SELECTOR, ".file-zoom-dialog")
    
    kv_zoom_body = modal.find_element(By.CSS_SELECTOR, ".kv-zoom-body")
    kv_zoom_caption = modal.find_element(By.CSS_SELECTOR, ".kv-zoom-caption")
    kv_zoom_size = modal.find_element(By.CSS_SELECTOR, ".kv-zoom-size")
    
    body_html = kv_zoom_body.get_attribute("innerHTML").strip()
    caption_text = kv_zoom_caption.text.strip()
    size_text = kv_zoom_size.text.strip()
    
    assert body_html == "" or "file-zoom-detail" not in body_html, \
        f"Preview body not cleared: {body_html[:100]}"
    assert caption_text == "", f"Preview caption not cleared: '{caption_text}'"
    assert size_text == "", f"Preview size not cleared: '{size_text}'"
    
    body_classes = kv_zoom_body.get_attribute("class")
    assert "file-thumb-loading" not in body_classes, \
        f"file-thumb-loading class still present: {body_classes}"
    
    modal_classes = modal.get_attribute("class")
    assert "rotatable" not in modal_classes, \
        f"rotatable class still present: {modal_classes}"
    assert "file-zoom-fullscreen" not in modal_classes, \
        f"file-zoom-fullscreen class still present: {modal_classes}"


@step(r'I press the Esc key')
def press_esc_key(context):
    from selenium.webdriver.common.keys import Keys
    
    modal = WebDriverWait(context.browser, 10).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".file-zoom-dialog"))
    )
    
    actions = ActionChains(context.browser)
    actions.move_to_element(modal).click().send_keys(Keys.ESCAPE).perform()
    
    WebDriverWait(context.browser, 10).until(
        EC.invisibility_of_element_located((By.CSS_SELECTOR, ".file-zoom-dialog.show"))
    )
    context.browser.wait_for_it()


@step(r'I click outside the modal \(on backdrop\)')
def click_outside_modal(context):
    modal = WebDriverWait(context.browser, 10).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".file-zoom-dialog"))
    )
    
    dialog = modal.find_element(By.CSS_SELECTOR, ".modal-dialog")
    dialog_location = dialog.location
    dialog_size = dialog.size
    
    x = dialog_location['x'] - 10
    y = dialog_location['y'] + dialog_size['height'] // 2
    
    actions = ActionChains(context.browser)
    actions.move_by_offset(x, y).click().perform()
    
    WebDriverWait(context.browser, 10).until(
        EC.invisibility_of_element_located((By.CSS_SELECTOR, ".file-zoom-dialog.show"))
    )
    context.browser.wait_for_it()


@step(r'I capture the first preview content')
def capture_first_preview_content(context):
    if not hasattr(context, 'captured_previews'):
        context.captured_previews = {}
    
    modal = WebDriverWait(context.browser, 10).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".file-zoom-dialog"))
    )
    kv_zoom_body = modal.find_element(By.CSS_SELECTOR, ".kv-zoom-body")
    kv_zoom_caption = modal.find_element(By.CSS_SELECTOR, ".kv-zoom-caption")
    
    context.captured_previews['first'] = {
        'body_html': kv_zoom_body.get_attribute("innerHTML"),
        'caption_text': kv_zoom_caption.text
    }


@step(r'the current preview should be different from the first preview')
def current_preview_different_from_first(context):
    assert hasattr(context, 'captured_previews'), "No captured previews found"
    assert 'first' in context.captured_previews, "First preview not captured"
    
    modal = WebDriverWait(context.browser, 10).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".file-zoom-dialog"))
    )
    kv_zoom_body = modal.find_element(By.CSS_SELECTOR, ".kv-zoom-body")
    kv_zoom_caption = modal.find_element(By.CSS_SELECTOR, ".kv-zoom-caption")
    
    current_body = kv_zoom_body.get_attribute("innerHTML")
    current_caption = kv_zoom_caption.text
    first = context.captured_previews['first']
    
    assert current_body != first['body_html'] or current_caption != first['caption_text'], \
        f"Current preview should be different from first preview. " \
        f"Current caption: '{current_caption}', First caption: '{first['caption_text']}'"


@step(r'the second file preview thumbnail is visible')
def second_file_preview_thumbnail_visible(context):
    thumbnails = WebDriverWait(context.browser, 10).until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".file-preview-frame"))
    )
    assert len(thumbnails) >= 2, f"Expected at least 2 thumbnails, found {len(thumbnails)}"
    assert thumbnails[1].is_displayed(), "Second file preview thumbnail is not displayed"


@step(r'I click the zoom button for the second file')
def click_second_zoom_button(context):
    zoom_buttons = WebDriverWait(context.browser, 10).until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".kv-file-zoom"))
    )
    assert len(zoom_buttons) >= 2, f"Expected at least 2 zoom buttons, found {len(zoom_buttons)}"
    
    try:
        zoom_buttons[1].click()
    except:
        context.browser.execute_script("arguments[0].click();", zoom_buttons[1])
    
    WebDriverWait(context.browser, 10).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".file-zoom-dialog"))
    )
    context.browser.wait_for_it()


@step(r'the preview body should be empty')
def preview_body_should_be_empty(context):
    modal = context.browser.find_element(By.CSS_SELECTOR, ".file-zoom-dialog")
    kv_zoom_body = modal.find_element(By.CSS_SELECTOR, ".kv-zoom-body")
    body_html = kv_zoom_body.get_attribute("innerHTML").strip()
    assert body_html == "" or "file-zoom-detail" not in body_html, \
        f"Preview body should be empty. Content: {body_html[:100]}"


@step(r'the preview caption should be empty')
def preview_caption_should_be_empty(context):
    modal = context.browser.find_element(By.CSS_SELECTOR, ".file-zoom-dialog")
    kv_zoom_caption = modal.find_element(By.CSS_SELECTOR, ".kv-zoom-caption")
    caption_text = kv_zoom_caption.text.strip()
    assert caption_text == "", f"Preview caption should be empty. Text: '{caption_text}'"


@step(r'the preview size should be empty')
def preview_size_should_be_empty(context):
    modal = context.browser.find_element(By.CSS_SELECTOR, ".file-zoom-dialog")
    kv_zoom_size = modal.find_element(By.CSS_SELECTOR, ".kv-zoom-size")
    size_text = kv_zoom_size.text.strip()
    assert size_text == "", f"Preview size should be empty. Text: '{size_text}'"


@step(r'the file-thumb-loading class should not be present')
def file_thumb_loading_not_present(context):
    modal = context.browser.find_element(By.CSS_SELECTOR, ".file-zoom-dialog")
    kv_zoom_body = modal.find_element(By.CSS_SELECTOR, ".kv-zoom-body")
    body_classes = kv_zoom_body.get_attribute("class")
    assert "file-thumb-loading" not in body_classes, \
        f"file-thumb-loading class should not be present. Classes: {body_classes}"


@step(r'the modal previewId data should be cleared')
def modal_previewid_cleared(context):
    modal = context.browser.find_element(By.CSS_SELECTOR, ".file-zoom-dialog")
    preview_id = context.browser.execute_script("return arguments[0].dataset.previewId;", modal)
    assert preview_id is None or preview_id == "", \
        f"previewId data should be cleared. Value: '{preview_id}'"


@step(r'the modal angle data should be cleared')
def modal_angle_cleared(context):
    modal = context.browser.find_element(By.CSS_SELECTOR, ".file-zoom-dialog")
    angle = context.browser.execute_script("return arguments[0].dataset.angle;", modal)
    assert angle is None or angle == "" or angle == "0", \
        f"angle data should be cleared. Value: '{angle}'"


@step(r'the rotatable class should be removed')
def rotatable_class_removed(context):
    modal = context.browser.find_element(By.CSS_SELECTOR, ".file-zoom-dialog")
    modal_classes = modal.get_attribute("class")
    assert "rotatable" not in modal_classes, \
        f"rotatable class should be removed. Classes: {modal_classes}"


@step(r'the file-zoom-fullscreen class should be removed')
def file_zoom_fullscreen_class_removed(context):
    modal = context.browser.find_element(By.CSS_SELECTOR, ".file-zoom-dialog")
    modal_classes = modal.get_attribute("class")
    assert "file-zoom-fullscreen" not in modal_classes, \
        f"file-zoom-fullscreen class should be removed. Classes: {modal_classes}"
