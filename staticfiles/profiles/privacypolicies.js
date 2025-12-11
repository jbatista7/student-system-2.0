const d = document;
// const $creditPrice = d.getElementById("creditPrice"),
//   creditValue = new Decimal($creditPrice.dataset.credit),
//   $qty = d.querySelector("input[type=number]"),
//   $form = d.getElementById("form-payu"),
const $spinnerBox = d.getElementById("spinner-box"),
  $sentAgree = d.getElementById("btn-sent-agree");

$spinnerBox.innerHTML = "";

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

// $sentAgree.addEventListener("click", (e) => {
//   $spinnerBox.innerHTML = '<div class="spinner-border" role="status"></div>';
//   $.ajax({
//     type: "POST",
//     url: "/profile/privacy-policies/accept/",
//     data: {
//       csrfmiddlewaretoken: csrftoken,
//       privacy_policies: true,
//     },
//     success: function (response) {
//       window.location.href(d.domain);
//     },
//     error: function (response) {
//       console.log(response);
//       //   window.location.reload();
//     },
//   });
//   $spinnerBox.innerHTML = "";
// });
//   $inputSignature = d.getElementById("signature"),
//   $divTxstate = d.getElementById("txstate");

// // https://getbootstrap.com/docs/5.0/components/modal/
// if ($divTxstate.textContent != "") {
//   const $txstateModal = new bootstrap.Modal(
//     document.getElementById("txstate-modal"),
//     {
//       keyboard: false,
//     }
//   );

//   $txstateModal.show();
//   setTimeout(() => {
//     $txstateModal.hide();
//   }, 2000);
// }

//   $spinnerBox.innerHTML = '<div class="spinner-border" role="status"></div>';
//   $.ajax({
//     type: "POST",
//     url: "/shop/signature/get/",
//     data: {
//       csrfmiddlewaretoken: csrftoken,
//       payu_merchantId: merchantId,
//       payu_referenceCode: referenceCode,
//       payu_amount: amount,
//       payu_currency: currency,
//     },
//     success: function (response) {
//       sign = response.sign;
//       $inputSignature.value = "";
//       $inputSignature.value = sign;
//       let $amount = d.querySelector("input[name=amount]");
//       $amount.value = amount;
//       $form.submit();
//     },
//     error: function (response) {
//       console.log(response);
//       //   window.location.reload();
//     },
//   });
//   $spinnerBox.innerHTML = "";

// // add multiple events to a listener
// // https://dev.to/ferdunt/multiple-events-to-a-listener-with-javascript-2bj8
// ["click", "keyup"].forEach((event) => $qty.addEventListener(event, showCredit));

// function showCredit(e) {
//   qty = e.target.value;
//   if (qty) {
//     // total = parseInt(qty) * creditValue;
//     // console.log(total);

//     total = creditValue.mul(qty).toNumber();

//     $creditPrice.textContent = "";
//     $creditPrice.textContent = total;
//   }
// }

// d.addEventListener("submit", (e) => {
//   e.preventDefault();
//   const $input = d.querySelectorAll("input[type=hidden]");

//   let amount = $creditPrice.textContent;

//   let merchantId = "";

//   let referenceCode = "";

//   let currency = "";

//   $input.forEach((input) => {
//     // console.log(input.name);
//     // console.log(input.value);
//     switch (input.name) {
//       case "merchantId":
//         merchantId = input.value;
//         break;
//       case "referenceCode":
//         referenceCode = input.value;
//         break;
//       case "currency":
//         currency = input.value;
//         break;

//       default:
//         break;
//     }
//   });

//   getSign(merchantId, referenceCode, amount, currency);
// });
