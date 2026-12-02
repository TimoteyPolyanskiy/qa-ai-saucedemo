# language: en
Feature: Login to Swag Labs
  As a shop customer
  I want to log in with my account
  So that I can see the product catalogue

  Background:
    Given the login page is open

  Scenario: Standard user logs in successfully
    When I log in as "standard_user" with password "secret_sauce"
    Then the products catalogue is shown

  Scenario Outline: Login is rejected with an error message
    When I log in as "<username>" with password "<password>"
    Then I see the error "<error>"
    And I stay on the login page

    Examples:
      | username        | password     | error                                                                     |
      | locked_out_user | secret_sauce | Epic sadface: Sorry, this user has been locked out.                       |
      | standard_user   | wrong_pass   | Epic sadface: Username and password do not match any user in this service |
