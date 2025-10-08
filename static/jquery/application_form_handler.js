$(document).ready(function () {
    $('#id_Institution').empty()

    $("#id_country").on("change", () => {
            $('#id_Institution').empty()
            const country_id = $("#id_country").val()
            fetch('users/institutions?' + new URLSearchParams({
                country: country_id
            })).then(response => {
                console.log(response.body)
                return response.json()

            }).then(institutions => {
                console.log(institutions)

                $.each(institutions, function (i, p) {
                    $('#id_Institution').append($('<option></option>').val(p.id).html(p.name));
                });
            })
        }
    )
})

