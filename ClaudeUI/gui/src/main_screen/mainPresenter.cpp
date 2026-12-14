#include <gui/main_screen/mainView.hpp>
#include <gui/main_screen/mainPresenter.hpp>
#include <gui/model/Model.hpp>

mainPresenter::mainPresenter(mainView& v)
    : view(v)
{

}

Channel& mainPresenter::channel(uint8_t id)
{
    return model->channel(id);
}

void mainPresenter::activate()
{

}

void mainPresenter::deactivate()
{

}
