$(function () {
    function bindCaptchaBtnClick() {
        $("#captcha-btn").click(function (event) {
            let $this = $(this);
            let email = $("input[name='email']").val();
            if (!email) {
                alert("Please enter your email first!");
                return;
            }
            // Disable the button temporarily
            $this.off('click');

            // Send AJAX request
            $.ajax('/auth/captcha?email=' + email, {
                method: 'GET',
                success: function (result) {
                    if (result['code'] == 200) {
                        alert("Verification code sent successfully!");
                    } else {
                        alert(result['message']);
                    }
                },
                fail: function (error) {
                    console.log(error);
                }
            });

            // Countdown
            let countdown = 6;
            let timer = setInterval(function () {
                if (countdown <= 0) {
                    $this.text('Get verification code');
                    // Clear the timer
                    clearInterval(timer);
                    // Rebind the click event
                    bindCaptchaBtnClick();
                } else {
                    countdown--;
                    $this.text(countdown + "s");
                }
            }, 1000);
        });
    }

    bindCaptchaBtnClick();
});
