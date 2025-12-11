// https://codepen.io/anitaparmar26/pen/BaLYMeN

// precision decimal
// https://github.com/MikeMcl/decimal.js-light/
//https://www.youtube.com/watch?v=pQOUHzkMdn4

const d = document;
// const $creditPrice = d.getElementById("creditPrice"),
//   creditValue = new Decimal($creditPrice.dataset.credit),
//   $qty = d.querySelector("input[type=number]"),
// let price = 0;
const $form = d.getElementById("form-payu"),
  $spinnerBox = d.getElementById("spinner-box"),
  $inputSignature = d.getElementById("signature");
// const  $inputCurrency = d.querySelector("input[name=currency]");

$spinnerBox.innerHTML = "";

let sign = "";

const getCookie = (name) => {
  let cookieValue = null;
  if (document.cookie && document.cookie !== "") {
    const cookies = document.cookie.split(";");
    for (let i = 0; i < cookies.length; i++) {
      const cookie = cookies[i].trim();
      // Does this cookie string begin with the name we want?
      if (cookie.substring(0, name.length + 1) === name + "=") {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
        break;
      }
    }
  }
  return cookieValue;
};
const csrftoken = getCookie("csrftoken");

const getSign = (merchantId, referenceCode, amount, currency) => {
  $spinnerBox.innerHTML = '<div class="spinner-border" role="status"></div>';
  $.ajax({
    type: "POST",
    url: "/shop/signature/get/",
    data: {
      csrfmiddlewaretoken: csrftoken,
      payu_merchantId: merchantId,
      payu_referenceCode: referenceCode,
      payu_amount: amount,
      payu_currency: currency,
    },
    success: function (response) {
      sign = response.sign;
      $inputSignature.value = "";
      $inputSignature.value = sign;
      let $amount = d.querySelector("input[name=amount]");
      $amount.value = amount;
      $form.submit();
    },
    error: function (response) {
      console.log(response);
      //   window.location.reload();
    },
  });
  $spinnerBox.innerHTML = "";
};

// add multiple events to a listener
// https://dev.to/ferdunt/multiple-events-to-a-listener-with-javascript-2bj8
// ["click", "keyup"].forEach((event) => $qty.addEventListener(event, showCredit));

// function getPrice(currentPrice) {
//   price = 0;
//   price = currentPrice;
// }

d.addEventListener("submit", (e) => {
  e.preventDefault();
  e.stopPropagation();
  //   https://sarbbottam.github.io/blog/2015/08/21/multiple-submit-buttons-and-javascript
  let activeElement = document.activeElement;
  //   if (activeElement.type === "submit") {
  //     console.log(activeElement.dataset.price);
  //   }
  const $input = d.querySelectorAll("input[type=hidden]");

  let amount = "";
  amount = activeElement.dataset.price;

  let merchantId = "";

  let referenceCode = "";

  let currency = "";

  $input.forEach((input) => {
    // console.log(input.name);
    // console.log(input.value);
    switch (input.name) {
      case "merchantId":
        merchantId = input.value;
        break;
      case "referenceCode":
        referenceCode = input.value;
        break;
      case "currency":
        currency = input.value;
        break;

      default:
        break;
    }
  });

  getSign(merchantId, referenceCode, amount, currency);
});
